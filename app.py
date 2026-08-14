import os, sys, json
from datetime import datetime
from flask import Flask, render_template, jsonify, request

sys.path.insert(0, os.path.dirname(__file__))
from crawler import fetch_all_hotspots
from matcher import analyze_hotspots, PRODUCTS
from copywriter import generate_all_copies, PLATFORM_PROMPTS
from scheduler import add_scheduled_post, get_all_posts, update_post_status, delete_post, get_posts_by_platform, get_posts_by_status, batch_update_posts
from publisher import get_login_status, publish_post, batch_publish_jichuang
import threading
import subprocess
from asset_generator import generate_qrcode_base64, generate_poster_text, generate_video_script, generate_aso_keywords
from aso_monitor import monitor_all_keywords, get_keyword_suggestions, search_appstore_keyword, ASO_KEYWORDS
from crm import (add_contact, get_contacts, create_campaign, get_campaigns,
                 send_campaign, get_send_logs, create_recall_campaign, RECALL_TEMPLATES)
from platform_rules import get_platform_rules, validate_content, get_optimal_posting_time

from hotspot_scorer import score_hotspot, batch_score_hotspots, SCORE_DIMENSIONS
from live_buddy import create_live_buddy, VOICES, EMOTION_MODES
from multi_platform_publisher import create_multi_platform_publisher, PLATFORM_CONFIG
from team_collab import create_team_collab, ROLES
from analytics_dashboard import create_dashboard
from asset_manager import create_asset_manager
from ai_self_eval import evaluate_content, optimize_content, auto_iterate_content, EVAL_DIMENSIONS
from agent_core import run_agent, run_agent_stream, get_products, add_product, update_product, delete_product, update_api_config, get_config_summary

app = Flask(__name__)
# Session密钥：优先从.env读取，未配置时自动生成一次性随机值（重启失效但不泄露）
_secret_from_env = os.getenv("SECRET_KEY", "")
app.secret_key = _secret_from_env if _secret_from_env else os.urandom(32).hex()

_hotspot_cache = {"data": None, "ts": None}

live_buddy_instance = create_live_buddy(PRODUCTS.get("jielingqi", {}))
multi_publisher = create_multi_platform_publisher()
team_collab = create_team_collab()
dashboard = create_dashboard()
asset_manager = create_asset_manager()


def get_cached_hotspots(force=False):
    global _hotspot_cache
    now = datetime.now()
    if not force and _hotspot_cache["data"] and _hotspot_cache["ts"]:
        if (now - _hotspot_cache["ts"]).seconds < 7200:
            return _hotspot_cache["data"]
    raw = fetch_all_hotspots()
    raw_items = raw.get("items", [])
    for item in raw_items:
        platform = item.get("platform", "")
        if isinstance(platform, str):
            if platform == "weibo":
                item["platform"] = "微博"
            elif platform == "zhihu":
                item["platform"] = "知乎"
            elif platform == "baidu":
                item["platform"] = "百度"
            elif platform == "toutiao":
                item["platform"] = "头条"
            elif platform == "douyin":
                item["platform"] = "抖音"
            elif platform == "xiaohongshu":
                item["platform"] = "小红书"
    analyzed = analyze_hotspots(raw_items)
    for item in analyzed:
        platform = item.get("platform", "")
        if isinstance(platform, str):
            if platform == "weibo":
                item["platform"] = "微博"
            elif platform == "zhihu":
                item["platform"] = "知乎"
            elif platform == "baidu":
                item["platform"] = "百度"
            elif platform == "toutiao":
                item["platform"] = "头条"
            elif platform == "douyin":
                item["platform"] = "抖音"
            elif platform == "xiaohongshu":
                item["platform"] = "小红书"
    result = {**raw, "items": analyzed, "total": len(analyzed)}
    _hotspot_cache = {"data": result, "ts": now}
    return result


# ─── Pages ────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html", products=PRODUCTS, platforms=PLATFORM_PROMPTS)

@app.route("/copywriter")
def page_copywriter():
    return render_template("copywriter.html", products=PRODUCTS, platforms=PLATFORM_PROMPTS)

@app.route("/publisher")
def page_publisher():
    return render_template("publisher.html", products=PRODUCTS, platforms=PLATFORM_PROMPTS)

@app.route("/assets")
def page_assets():
    return render_template("assets.html", products=PRODUCTS)

@app.route("/aso")
def page_aso():
    return render_template("aso.html", products=PRODUCTS, aso_keywords=ASO_KEYWORDS)

@app.route("/crm")
def page_crm():
    return render_template("crm.html", products=PRODUCTS, recall_templates=RECALL_TEMPLATES)

@app.route("/dashboard")
def page_dashboard():
    return render_template("dashboard.html", products=PRODUCTS)

@app.route("/live-buddy")
def page_live_buddy():
    return render_template("live_buddy.html", products=PRODUCTS, voices=VOICES, emotions=EMOTION_MODES)

@app.route("/team")
def page_team():
    return render_template("team.html", products=PRODUCTS, roles=ROLES)

@app.route("/analytics")
def page_analytics():
    return render_template("analytics.html", products=PRODUCTS)

@app.route("/asset-manager")
def page_asset_manager():
    return render_template("asset_manager.html", products=PRODUCTS)

@app.route("/agent")
def page_agent():
    return render_template("agent_chat.html", products=get_products())

@app.route("/agent/settings")
def page_agent_settings():
    return render_template("agent_settings.html", config=get_config_summary(), products=get_products())


# ─── Hotspot API ──────────────────────────────────────────
@app.route("/api/hotspots")
def api_hotspots():
    try:
        return jsonify({"success": True, "data": get_cached_hotspots()})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/hotspots/refresh")
def api_hotspots_refresh():
    try:
        return jsonify({"success": True, "data": get_cached_hotspots(force=True)})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/hotspots/score", methods=["POST"])
def api_hotspot_score():
    body = request.json or {}
    keyword = body.get("keyword", "")
    product_id = body.get("product_id", "jielingqi")
    if not keyword:
        return jsonify({"success": False, "error": "缺少 keyword"})
    try:
        result = score_hotspot(keyword, PRODUCTS.get(product_id, {}))
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/hotspots/batch-score", methods=["POST"])
def api_hotspot_batch_score():
    body = request.json or {}
    keywords = body.get("keywords", [])
    product_id = body.get("product_id", "jielingqi")
    if not keywords:
        return jsonify({"success": False, "error": "缺少 keywords"})
    try:
        results = batch_score_hotspots(keywords, PRODUCTS.get(product_id, {}))
        return jsonify({"success": True, "data": results})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/hotspots/score-dimensions")
def api_score_dimensions():
    return jsonify({"success": True, "data": SCORE_DIMENSIONS})


# ─── Copywriter API ───────────────────────────────────────
@app.route("/api/generate", methods=["POST"])
def api_generate():
    body = request.json or {}
    keyword = body.get("keyword", "")
    product_id = body.get("product_id", "")
    platforms = body.get("platforms") or list(PLATFORM_PROMPTS.keys())
    hot_value = body.get("hot_value", 0)
    if not keyword or product_id not in PRODUCTS:
        return jsonify({"success": False, "error": "缺少 keyword 或无效 product_id"})
    try:
        copies = generate_all_copies(keyword, product_id, hot_value, platforms)
        return jsonify({"success": True, "keyword": keyword,
                        "product_name": PRODUCTS[product_id]["name"], "copies": copies})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/eval-content", methods=["POST"])
def api_eval_content():
    body = request.json or {}
    content = body.get("content", "")
    platform = body.get("platform", "抖音")
    product_id = body.get("product_id", "jielingqi")
    if not content:
        return jsonify({"success": False, "error": "缺少 content"})
    try:
        result = evaluate_content(content, platform, PRODUCTS.get(product_id, {}))
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/optimize-content", methods=["POST"])
def api_optimize_content():
    body = request.json or {}
    content = body.get("content", "")
    eval_result = body.get("eval_result", {})
    platform = body.get("platform", "抖音")
    product_id = body.get("product_id", "jielingqi")
    if not content:
        return jsonify({"success": False, "error": "缺少 content"})
    try:
        result = optimize_content(content, eval_result, platform, PRODUCTS.get(product_id, {}))
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/auto-iterate", methods=["POST"])
def api_auto_iterate():
    body = request.json or {}
    content = body.get("content", "")
    platform = body.get("platform", "抖音")
    product_id = body.get("product_id", "jielingqi")
    max_iterations = body.get("max_iterations", 3)
    if not content:
        return jsonify({"success": False, "error": "缺少 content"})
    try:
        result = auto_iterate_content(content, platform, PRODUCTS.get(product_id, {}), max_iterations)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/eval-dimensions")
def api_eval_dimensions():
    return jsonify({"success": True, "data": EVAL_DIMENSIONS})


# ─── Scheduler / Publisher API ────────────────────────────
@app.route("/api/posts", methods=["GET"])
def api_posts_list():
    return jsonify({"success": True, "data": get_all_posts()})

@app.route("/api/posts", methods=["POST"])
def api_posts_create():
    body = request.json or {}
    post = add_scheduled_post(
        keyword=body.get("keyword", ""),
        product_id=body.get("product_id", ""),
        platform_id=body.get("platform_id", ""),
        content=body.get("content", ""),
        scheduled_time_str=body.get("scheduled_time", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    return jsonify({"success": True, "data": post})

@app.route("/api/posts/<int:post_id>", methods=["DELETE"])
def api_posts_delete(post_id):
    delete_post(post_id)
    return jsonify({"success": True})

@app.route("/api/posts/<int:post_id>/status", methods=["PUT"])
def api_posts_status(post_id):
    status = (request.json or {}).get("status", "")
    update_post_status(post_id, status)
    return jsonify({"success": True})

@app.route("/api/login-status")
def api_login_status():
    return jsonify({"success": True, "data": get_login_status()})

@app.route("/api/publish", methods=["POST"])
def api_publish():
    body = request.json or {}
    platform_id = body.get("platform_id", "")
    content = body.get("content", "")
    title = body.get("title", "")
    if not platform_id or not content:
        return jsonify({"success": False, "error": "缺少 platform_id 或 content"})
    try:
        result = publish_post({"platform_id": platform_id, "content": content, "title": title})
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/publish/batch-jichuang", methods=["POST"])
def api_batch_publish_jichuang():
    try:
        result = batch_publish_jichuang()
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/publish/multi", methods=["POST"])
def api_multi_publish():
    body = request.json or {}
    content = body.get("content", "")
    platform_ids = body.get("platform_ids", [])
    title = body.get("title", "")
    if not content or not platform_ids:
        return jsonify({"success": False, "error": "缺少 content 或 platform_ids"})
    try:
        result = multi_publisher.batch_publish(content, platform_ids, title)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/publish/platform-status")
def api_platform_status():
    try:
        status = multi_publisher.get_platform_status()
        return jsonify({"success": True, "data": status})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/publish/suggest-platforms")
def api_suggest_platforms():
    content_type = request.args.get("content_type", "general")
    try:
        suggestions = multi_publisher.get_suggested_platforms(content_type)
        return jsonify({"success": True, "data": suggestions})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/publish/adapt", methods=["POST"])
def api_adapt_content():
    body = request.json or {}
    content = body.get("content", "")
    platform_id = body.get("platform_id", "")
    if not content or not platform_id:
        return jsonify({"success": False, "error": "缺少 content 或 platform_id"})
    try:
        result = multi_publisher.adapt_content(content, platform_id)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


# ─── Auto Publish ──────────────────────────────────────────
auto_publish_status = {
    "running": False,
    "start_time": None,
    "log": []
}

def run_auto_publish():
    global auto_publish_status
    auto_publish_status["running"] = True
    auto_publish_status["start_time"] = datetime.now()
    auto_publish_status["log"] = []
    
    try:
        import sys
        import os
        script_path = os.path.join(os.path.dirname(__file__), "auto_publish.py")
        
        process = subprocess.Popen(
            [sys.executable, script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        
        for line in process.stdout:
            auto_publish_status["log"].append(line.rstrip())
            if len(auto_publish_status["log"]) > 100:
                auto_publish_status["log"] = auto_publish_status["log"][-100:]
        
        process.wait()
        
    except Exception as e:
        auto_publish_status["log"].append(f"❌ 自动化流程出错: {str(e)}")
    
    auto_publish_status["running"] = False

@app.route("/api/auto-publish/start", methods=["POST"])
def api_start_auto_publish():
    global auto_publish_status
    if auto_publish_status["running"]:
        return jsonify({"success": False, "error": "自动化流程已经在运行中"})
    
    thread = threading.Thread(target=run_auto_publish, daemon=True)
    thread.start()
    
    return jsonify({"success": True, "message": "自动化流程已启动"})

@app.route("/api/auto-publish/status", methods=["GET"])
def api_auto_publish_status():
    global auto_publish_status
    return jsonify(auto_publish_status)


# ─── Platform Rules API ─────────────────────────────────────
@app.route("/api/platform-rules/<platform_id>")
def api_platform_rules(platform_id):
    rules = get_platform_rules(platform_id)
    return jsonify({"success": True, "data": rules})

@app.route("/api/validate-content", methods=["POST"])
def api_validate_content():
    body = request.json or {}
    platform_id = body.get("platform_id", "")
    content = body.get("content", "")
    if not platform_id or not content:
        return jsonify({"success": False, "error": "缺少 platform_id 或 content"})
    result = validate_content(platform_id, content)
    return jsonify({"success": True, "data": result})

@app.route("/api/optimal-posting-times/<platform_id>")
def api_optimal_posting_times(platform_id):
    times = get_optimal_posting_time(platform_id)
    return jsonify({"success": True, "data": times})


# ─── Enhanced Scheduler API ─────────────────────────────────
@app.route("/api/posts/platform/<platform_id>")
def api_posts_by_platform(platform_id):
    posts = get_posts_by_platform(platform_id)
    return jsonify({"success": True, "data": posts})

@app.route("/api/posts/status/<status>")
def api_posts_by_status(status):
    posts = get_posts_by_status(status)
    return jsonify({"success": True, "data": posts})

@app.route("/api/posts/batch-update", methods=["PUT"])
def api_posts_batch_update():
    body = request.json or {}
    post_ids = body.get("post_ids", [])
    status = body.get("status", "")
    if not post_ids or not status:
        return jsonify({"success": False, "error": "缺少 post_ids 或 status"})
    updated = batch_update_posts(post_ids, status)
    return jsonify({"success": True, "updated": updated})


# ─── Asset Generator API ──────────────────────────────────
@app.route("/api/assets/qrcode", methods=["POST"])
def api_qrcode():
    body = request.json or {}
    url = body.get("url", "https://qingguoguang.com")
    qr_b64 = generate_qrcode_base64(url)
    return jsonify({"success": True, "qrcode_base64": qr_b64, "url": url})

@app.route("/api/assets/poster", methods=["POST"])
def api_poster():
    body = request.json or {}
    poster = generate_poster_text(
        product_id=body.get("product_id", "jielingqi"),
        headline=body.get("headline", ""),
        subtext=body.get("subtext", ""),
        hotspot=body.get("hotspot", ""),
    )
    return jsonify({"success": True, "data": poster})

@app.route("/api/assets/video-script", methods=["POST"])
def api_video_script():
    body = request.json or {}
    product_id = body.get("product_id", "jielingqi")
    keyword = body.get("keyword", "热点")
    if product_id not in PRODUCTS:
        return jsonify({"success": False, "error": "无效 product_id"})
    script = generate_video_script(keyword, product_id, PRODUCTS[product_id])
    return jsonify({"success": True, "data": script})

@app.route("/api/assets/aso-keywords", methods=["POST"])
def api_aso_keywords():
    body = request.json or {}
    product_id = body.get("product_id", "jielingqi")
    if product_id not in PRODUCTS:
        return jsonify({"success": False, "error": "无效 product_id"})
    result = generate_aso_keywords(product_id, PRODUCTS[product_id])
    return jsonify({"success": True, "data": result})


# ─── Asset Manager API ────────────────────────────────────
@app.route("/api/asset-manager/assets", methods=["GET"])
def api_assets_list():
    file_type = request.args.get("type")
    tag = request.args.get("tag")
    assets = asset_manager.list_assets(file_type, tag)
    return jsonify({"success": True, "data": assets})

@app.route("/api/asset-manager/assets", methods=["POST"])
def api_assets_upload():
    body = request.json or {}
    filename = body.get("filename", "")
    file_type = body.get("file_type", "")
    size = body.get("size", 0)
    path = body.get("path", "")
    if not filename or not file_type:
        return jsonify({"success": False, "error": "缺少 filename 或 file_type"})
    asset = asset_manager.upload_asset(filename, file_type, size, path)
    return jsonify({"success": True, "data": asset})

@app.route("/api/asset-manager/assets/<asset_id>", methods=["GET"])
def api_assets_get(asset_id):
    asset = asset_manager.get_asset(asset_id)
    return jsonify({"success": True, "data": asset})

@app.route("/api/asset-manager/assets/<asset_id>", methods=["DELETE"])
def api_assets_delete(asset_id):
    result = asset_manager.delete_asset(asset_id)
    return jsonify({"success": True, "data": result})

@app.route("/api/asset-manager/assets/<asset_id>/tags", methods=["POST"])
def api_assets_add_tag(asset_id):
    body = request.json or {}
    tag = body.get("tag", "")
    if not tag:
        return jsonify({"success": False, "error": "缺少 tag"})
    result = asset_manager.add_tag_to_asset(asset_id, tag)
    return jsonify({"success": True, "data": result})

@app.route("/api/asset-manager/assets/<asset_id>/tags/<tag>", methods=["DELETE"])
def api_assets_remove_tag(asset_id, tag):
    result = asset_manager.remove_tag_from_asset(asset_id, tag)
    return jsonify({"success": True, "data": result})

@app.route("/api/asset-manager/assets/<asset_id>/description", methods=["PUT"])
def api_assets_update_description(asset_id):
    body = request.json or {}
    description = body.get("description", "")
    result = asset_manager.update_asset_description(asset_id, description)
    return jsonify({"success": True, "data": result})

@app.route("/api/asset-manager/search", methods=["GET"])
def api_assets_search():
    query = request.args.get("q", "")
    results = asset_manager.search_assets(query)
    return jsonify({"success": True, "data": results})

@app.route("/api/asset-manager/tags")
def api_assets_tags():
    tags = asset_manager.get_all_tags()
    stats = asset_manager.get_tag_stats()
    return jsonify({"success": True, "data": {"tags": tags, "stats": stats}})

@app.route("/api/asset-manager/stats")
def api_assets_stats():
    type_stats = asset_manager.get_type_stats()
    usage_stats = asset_manager.get_usage_stats()
    return jsonify({"success": True, "data": {"type_stats": type_stats, "usage_stats": usage_stats}})


# ─── ASO Monitor API ──────────────────────────────────────
@app.route("/api/aso/monitor")
def api_aso_monitor():
    try:
        report = monitor_all_keywords()
        return jsonify({"success": True, "data": report})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/aso/search", methods=["POST"])
def api_aso_search():
    body = request.json or {}
    keyword = body.get("keyword", "")
    if not keyword:
        return jsonify({"success": False, "error": "缺少 keyword"})
    results = search_appstore_keyword(keyword)
    return jsonify({"success": True, "keyword": keyword, "data": results})

@app.route("/api/aso/suggestions/<product_id>")
def api_aso_suggestions(product_id):
    if product_id not in PRODUCTS:
        return jsonify({"success": False, "error": "无效 product_id"})
    suggestions = get_keyword_suggestions(product_id)
    return jsonify({"success": True, "data": suggestions})


# ─── CRM API ──────────────────────────────────────────────
@app.route("/api/crm/contacts", methods=["GET"])
def api_contacts_list():
    product = request.args.get("product")
    tag = request.args.get("tag")
    return jsonify({"success": True, "data": get_contacts(product, tag)})

@app.route("/api/crm/contacts", methods=["POST"])
def api_contacts_add():
    body = request.json or {}
    contact = add_contact(
        phone=body.get("phone", ""),
        name=body.get("name", ""),
        product_interest=body.get("product_interest", ""),
        tags=body.get("tags", []),
    )
    return jsonify({"success": True, "data": contact})

@app.route("/api/crm/campaigns", methods=["GET"])
def api_campaigns_list():
    return jsonify({"success": True, "data": get_campaigns()})

@app.route("/api/crm/campaigns", methods=["POST"])
def api_campaigns_create():
    body = request.json or {}
    campaign = create_campaign(
        name=body.get("name", ""),
        product_id=body.get("product_id", ""),
        message_template=body.get("message_template", ""),
        target_tag=body.get("target_tag", ""),
        schedule_time=body.get("schedule_time"),
    )
    return jsonify({"success": True, "data": campaign})

@app.route("/api/crm/campaigns/<int:cid>/send", methods=["POST"])
def api_campaigns_send(cid):
    result = send_campaign(cid)
    return jsonify(result)

@app.route("/api/crm/campaigns/recall", methods=["POST"])
def api_recall():
    body = request.json or {}
    product_id = body.get("product_id", "")
    msg = body.get("message", "")
    campaign = create_recall_campaign(product_id, msg)
    return jsonify({"success": True, "data": campaign})

@app.route("/api/crm/logs")
def api_crm_logs():
    cid = request.args.get("campaign_id")
    logs = get_send_logs(int(cid) if cid else None)
    return jsonify({"success": True, "data": logs})


# ─── Live Buddy API ───────────────────────────────────────
@app.route("/api/live-buddy/status")
def api_live_buddy_status():
    try:
        status = live_buddy_instance.get_status()
        return jsonify({"success": True, "data": status})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/live-buddy/set-voice", methods=["POST"])
def api_live_buddy_set_voice():
    body = request.json or {}
    voice_id = body.get("voice_id", "")
    if not voice_id:
        return jsonify({"success": False, "error": "缺少 voice_id"})
    live_buddy_instance.set_voice(voice_id)
    return jsonify({"success": True, "voice": live_buddy_instance.get_status()["voice"]})

@app.route("/api/live-buddy/set-emotion", methods=["POST"])
def api_live_buddy_set_emotion():
    body = request.json or {}
    emotion_id = body.get("emotion_id", "")
    if not emotion_id:
        return jsonify({"success": False, "error": "缺少 emotion_id"})
    live_buddy_instance.set_emotion(emotion_id)
    return jsonify({"success": True, "emotion": live_buddy_instance.get_status()["emotion"]})

@app.route("/api/live-buddy/chat", methods=["POST"])
def api_live_buddy_chat():
    body = request.json or {}
    message = body.get("message", "")
    if not message:
        return jsonify({"success": False, "error": "缺少 message"})
    try:
        result = live_buddy_instance.chat(message)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/live-buddy/intro")
def api_live_buddy_intro():
    try:
        intro = live_buddy_instance.generate_intro()
        return jsonify({"success": True, "data": intro})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/live-buddy/script")
def api_live_buddy_script():
    feature = request.args.get("feature", "")
    try:
        script = live_buddy_instance.generate_product_script(feature)
        return jsonify({"success": True, "data": script})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


# ─── Team Collaboration API ───────────────────────────────
@app.route("/api/team/spaces", methods=["GET"])
def api_team_spaces():
    spaces = team_collab.list_spaces()
    return jsonify({"success": True, "data": spaces})

@app.route("/api/team/spaces", methods=["POST"])
def api_team_create_space():
    body = request.json or {}
    name = body.get("name", "")
    description = body.get("description", "")
    if not name:
        return jsonify({"success": False, "error": "缺少 name"})
    space = team_collab.create_space(name, description)
    return jsonify({"success": True, "data": space})

@app.route("/api/team/spaces/<space_id>", methods=["GET"])
def api_team_get_space(space_id):
    space = team_collab.get_space(space_id)
    return jsonify({"success": True, "data": space})

@app.route("/api/team/spaces/<space_id>/members", methods=["GET"])
def api_team_space_members(space_id):
    members = team_collab.list_members(space_id)
    return jsonify({"success": True, "data": members})

@app.route("/api/team/spaces/<space_id>/members", methods=["POST"])
def api_team_add_member(space_id):
    body = request.json or {}
    name = body.get("name", "")
    email = body.get("email", "")
    role = body.get("role", "editor")
    if not name or not email:
        return jsonify({"success": False, "error": "缺少 name 或 email"})
    member = team_collab.add_member_to_space(space_id, name, email, role)
    return jsonify({"success": True, "data": member})

@app.route("/api/team/spaces/<space_id>/members/<user_id>", methods=["DELETE"])
def api_team_remove_member(space_id, user_id):
    result = team_collab.remove_member_from_space(space_id, user_id)
    return jsonify({"success": True, "data": result})

@app.route("/api/team/spaces/<space_id>/members/<user_id>/role", methods=["PUT"])
def api_team_update_role(space_id, user_id):
    body = request.json or {}
    role = body.get("role", "")
    if not role:
        return jsonify({"success": False, "error": "缺少 role"})
    result = team_collab.update_member_role(space_id, user_id, role)
    return jsonify({"success": True, "data": result})

@app.route("/api/team/spaces/<space_id>/stats")
def api_team_space_stats(space_id):
    stats = team_collab.get_space_stats(space_id)
    return jsonify({"success": True, "data": stats})

@app.route("/api/team/spaces/<space_id>/activities")
def api_team_space_activities(space_id):
    limit = int(request.args.get("limit", 20))
    activities = team_collab.get_activities(space_id, limit)
    return jsonify({"success": True, "data": activities})

@app.route("/api/team/roles")
def api_team_roles():
    return jsonify({"success": True, "data": ROLES})


# ─── Analytics Dashboard API ──────────────────────────────
@app.route("/api/analytics/overview")
def api_analytics_overview():
    stats = dashboard.get_overview_stats()
    return jsonify({"success": True, "data": stats})

@app.route("/api/analytics/platforms")
def api_analytics_platforms():
    platform = request.args.get("platform")
    stats = dashboard.get_platform_stats(platform)
    return jsonify({"success": True, "data": stats})

@app.route("/api/analytics/trend")
def api_analytics_trend():
    days = int(request.args.get("days", 7))
    trend = dashboard.get_trend_data(days)
    return jsonify({"success": True, "data": trend})

@app.route("/api/analytics/top-content")
def api_analytics_top_content():
    limit = int(request.args.get("limit", 10))
    top = dashboard.get_top_content(limit)
    return jsonify({"success": True, "data": top})

@app.route("/api/analytics/engagement")
def api_analytics_engagement():
    metrics = dashboard.get_engagement_metrics()
    return jsonify({"success": True, "data": metrics})

@app.route("/api/analytics/export")
def api_analytics_export():
    format_type = request.args.get("format", "json")
    data = dashboard.export_data(format_type)
    return jsonify({"success": True, "data": data, "format": format_type})

@app.route("/api/analytics/add-metric", methods=["POST"])
def api_analytics_add_metric():
    body = request.json or {}
    metric_type = body.get("type", "")
    value = body.get("value", 0)
    unit = body.get("unit", "")
    platform = body.get("platform", "")
    content_id = body.get("content_id", "")
    if not metric_type:
        return jsonify({"success": False, "error": "缺少 type"})
    dashboard.add_metric(metric_type, value, unit, platform, content_id)
    return jsonify({"success": True})


# ─── Dashboard API ────────────────────────────────────────
@app.route("/api/model-status")
def api_model_status():
    from copywriter import get_model_status
    return jsonify({"success": True, "data": get_model_status()})

@app.route("/api/dashboard/summary")
def api_dashboard_summary():
    posts = get_all_posts()
    contacts = get_contacts()
    campaigns = get_campaigns()
    hotspots = _hotspot_cache.get("data") or {}
    analytics_overview = dashboard.get_overview_stats()
    return jsonify({
        "success": True,
        "data": {
            "total_posts": len(posts),
            "published_posts": len([p for p in posts if p["status"] == "published"]),
            "pending_posts": len([p for p in posts if p["status"] == "pending"]),
            "total_contacts": len(contacts),
            "total_campaigns": len(campaigns),
            "hotspot_count": hotspots.get("total", 0),
            "last_hotspot_update": hotspots.get("collected_at", "未采集"),
            "posts_by_platform": _count_by(posts, "platform_id"),
            "posts_by_product": _count_by(posts, "product_id"),
            "analytics": analytics_overview,
        }
    })


def _count_by(items, key):
    result = {}
    for item in items:
        k = item.get(key, "unknown")
        result[k] = result.get(k, 0) + 1
    return result


# ─── Agent API（LangGraph Agent 接口）─────────────────────
@app.route("/api/agent/run", methods=["POST"])
def api_agent_run():
    """Agent同步执行接口：接收自然语言任务目标，返回Agent完整执行结果"""
    body = request.json or {}                            # 获取请求体
    goal = body.get("goal", "")                          # 用户任务目标
    product_id = body.get("product_id", "")              # 指定产品（可选）
    platform_ids = body.get("platform_ids", [])           # 指定平台（可选）
    if not goal:                                         # 缺少目标时
        return jsonify({"success": False, "error": "缺少任务目标 goal"}), 400
    try:
        result = run_agent(goal, product_id, platform_ids)  # 运行Agent
        # 提取消息历史用于前端展示
        messages = []                                    # 消息列表
        for msg in result.get("messages", []):           # 遍历消息
            msg_type = msg.__class__.__name__            # 消息类型
            content = msg.content if hasattr(msg, "content") else str(msg)  # 消息内容
            tool_calls = getattr(msg, "tool_calls", None)  # 工具调用
            messages.append({
                "type": msg_type,                        # 类型（HumanMessage/AIMessage/ToolMessage）
                "content": content,                      # 文本内容
                "tool_calls": tool_calls,                # 工具调用信息
            })
        return jsonify({"success": True, "messages": messages, "result": result.get("final_result", {})})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/agent/stream", methods=["POST"])
def api_agent_stream():
    """Agent流式执行接口：逐步返回Agent思考过程和工具调用结果（SSE推送）"""
    from flask import Response                           # 延迟导入
    body = request.json or {}                            # 获取请求体
    goal = body.get("goal", "")                          # 任务目标
    product_id = body.get("product_id", "")              # 产品ID
    platform_ids = body.get("platform_ids", [])           # 平台列表
    if not goal:                                         # 缺少目标
        return jsonify({"success": False, "error": "缺少任务目标 goal"}), 400

    def generate():                                      # SSE生成器函数
        try:
            for output in run_agent_stream(goal, product_id, platform_ids):  # 流式执行
                # output是dict，key为节点名，value为该节点返回的状态更新
                for node_name, state_update in output.items():
                    # 提取新增的消息
                    new_messages = state_update.get("messages", [])  # 新消息列表
                    for msg in new_messages:             # 遍历新消息
                        msg_type = msg.__class__.__name__  # 消息类型
                        content = msg.content if hasattr(msg, "content") else str(msg)  # 内容
                        tool_calls = getattr(msg, "tool_calls", None)  # 工具调用
                        import json as _json             # JSON模块
                        # 构造SSE数据
                        sse_data = _json.dumps({
                            "node": node_name,           # 节点名（agent/tools）
                            "type": msg_type,            # 消息类型
                            "content": content,          # 内容
                            "tool_calls": tool_calls,    # 工具调用
                        }, ensure_ascii=False)
                        yield f"data: {sse_data}\n\n"    # SSE格式输出
            yield f"data: {_json.dumps({'done': True}, ensure_ascii=False)}\n\n"  # 完成信号
        except Exception as e:
            import json as _json
            yield f"data: {_json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"  # 错误信息

    return Response(generate(), mimetype="text/event-stream")  # 返回SSE响应


# ─── Agent 配置管理 API ───────────────────────────────────
@app.route("/api/agent/config", methods=["GET"])
def api_agent_config_get():
    """获取Agent配置摘要（API Key脱敏）"""
    return jsonify({"success": True, "data": get_config_summary()})


@app.route("/api/agent/config", methods=["POST"])
def api_agent_config_update():
    """更新Agent配置（API Key、模型、Base URL等）"""
    body = request.json or {}                            # 获取请求体
    api_key = body.get("api_key")                        # API Key
    model = body.get("model")                            # 模型名
    base_url = body.get("base_url")                      # Base URL
    temperature = body.get("temperature")                # 温度
    anthropic_url = body.get("anthropic_url")            # Anthropic URL
    update_api_config(api_key, model, base_url, temperature, anthropic_url)  # 更新配置
    return jsonify({"success": True, "data": get_config_summary()})


# ─── 产品管理 API（用户自定义产品入口）────────────────────
@app.route("/api/agent/products", methods=["GET"])
def api_agent_products_list():
    """获取所有产品列表"""
    return jsonify({"success": True, "data": get_products()})


@app.route("/api/agent/products", methods=["POST"])
def api_agent_products_add():
    """添加新产品（用户手动输入产品信息）"""
    body = request.json or {}                            # 获取请求体
    product_id = body.get("product_id", "")              # 产品ID
    product_info = body.get("product_info", {})           # 产品详情
    if not product_id or not product_info:               # 缺少参数
        return jsonify({"success": False, "error": "缺少 product_id 或 product_info"}), 400
    add_product(product_id, product_info)                # 添加产品
    return jsonify({"success": True, "data": get_products()})


@app.route("/api/agent/products/<product_id>", methods=["PUT"])
def api_agent_products_update(product_id):
    """更新产品信息"""
    body = request.json or {}                            # 获取请求体
    product_info = body.get("product_info", body)        # 产品详情
    update_product(product_id, product_info)             # 更新产品
    return jsonify({"success": True, "data": get_products()})


@app.route("/api/agent/products/<product_id>", methods=["DELETE"])
def api_agent_products_delete(product_id):
    """删除产品"""
    delete_product(product_id)                           # 删除产品
    return jsonify({"success": True, "data": get_products()})


if __name__ == "__main__":
    from scheduler import start_scheduler
    start_scheduler()
    port = int(os.getenv("PORT", 5000))
    print(f"\n🚀 推广自动化系统已启动！")
    print(f"   访问地址: http://127.0.0.1:{port}\n")
    app.run(host="0.0.0.0", port=port, debug=False)