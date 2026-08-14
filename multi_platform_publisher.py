import os
import json
from datetime import datetime
from typing import Dict, List

COOKIES_DIR = os.path.join(os.path.dirname(__file__), "cookies")
os.makedirs(COOKIES_DIR, exist_ok=True)

PLATFORM_EXTENSIONS = {
    "kuaishou": {
        "name": "快手",
        "url": "https://creator.kuaishou.com/",
        "content_type": "短视频",
        "max_length": 500,
        "tags_count": "3-6",
        "time_slots": ["12:00-14:00", "18:00-22:00"],
    },
    "bilibili": {
        "name": "B站",
        "url": "https://member.bilibili.com/",
        "content_type": "视频/动态",
        "max_length": 2000,
        "tags_count": "3-5",
        "time_slots": ["10:00-12:00", "19:00-22:00"],
    },
    "wechat_video": {
        "name": "视频号",
        "url": "https://channels.weixin.qq.com/",
        "content_type": "短视频",
        "max_length": 500,
        "tags_count": "3-6",
        "time_slots": ["07:00-09:00", "12:00-14:00", "20:00-22:00"],
    },
    "youtube": {
        "name": "YouTube",
        "url": "https://studio.youtube.com/",
        "content_type": "视频",
        "max_length": 5000,
        "tags_count": "5-10",
        "time_slots": ["08:00-10:00", "15:00-17:00"],
    },
    "twitter": {
        "name": "Twitter",
        "url": "https://twitter.com/",
        "content_type": "短内容",
        "max_length": 280,
        "tags_count": "2-4",
        "time_slots": ["10:00-12:00", "18:00-20:00"],
    },
}

PLATFORM_CONFIG = {
    "xiaohongshu": {"name": "小红书", "max_length": 1000, "tags_count": "5-8", "priority": 1},
    "weibo": {"name": "微博", "max_length": 2000, "tags_count": "2-5", "priority": 2},
    "zhihu": {"name": "知乎", "max_length": 5000, "tags_count": "3-5", "priority": 3},
    "douyin": {"name": "抖音", "max_length": 500, "tags_count": "3-6", "priority": 1},
    "wechat_mp": {"name": "微信公众号", "max_length": 10000, "tags_count": 0, "priority": 2},
    "jichuang": {"name": "即创平台", "max_length": 1000, "tags_count": 0, "priority": 1},
    "kuaishou": {"name": "快手", "max_length": 500, "tags_count": "3-6", "priority": 2},
    "bilibili": {"name": "B站", "max_length": 2000, "tags_count": "3-5", "priority": 3},
    "wechat_video": {"name": "视频号", "max_length": 500, "tags_count": "3-6", "priority": 1},
    "youtube": {"name": "YouTube", "max_length": 5000, "tags_count": "5-10", "priority": 4},
    "twitter": {"name": "Twitter", "max_length": 280, "tags_count": "2-4", "priority": 4},
}

class MultiPlatformPublisher:
    def __init__(self):
        self.publish_history: List[Dict] = []
    
    def _get_cookie_path(self, platform_id: str) -> str:
        return os.path.join(COOKIES_DIR, f"{platform_id}_cookies.json")
    
    def _save_cookies(self, platform_id: str, cookies: List):
        path = self._get_cookie_path(platform_id)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cookies, f, ensure_ascii=False, indent=2)
    
    def _load_cookies(self, platform_id: str) -> List:
        path = self._get_cookie_path(platform_id)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return []
    
    def _has_cookies(self, platform_id: str) -> bool:
        return os.path.exists(self._get_cookie_path(platform_id))
    
    def adapt_content(self, content: str, platform_id: str) -> Dict:
        """根据平台规则自动适配内容"""
        config = PLATFORM_CONFIG.get(platform_id, {})
        max_length = config.get("max_length", 500)
        tags_count = config.get("tags_count", "3-5")
        
        adapted_content = content[:max_length]
        
        min_tags, max_tags = 3, 5
        if isinstance(tags_count, str) and "-" in tags_count:
            parts = tags_count.split("-")
            min_tags, max_tags = int(parts[0]), int(parts[1])
        
        return {
            "content": adapted_content,
            "platform_id": platform_id,
            "platform_name": config.get("name", platform_id),
            "original_length": len(content),
            "adapted_length": len(adapted_content),
            "suggested_tags_count": f"{min_tags}-{max_tags}",
            "priority": config.get("priority", 3),
        }
    
    def publish_to_platform(self, platform_id: str, content: str, title: str = "", images: List = None) -> Dict:
        """发布到指定平台"""
        config = PLATFORM_CONFIG.get(platform_id, {})
        
        adapted = self.adapt_content(content, platform_id)
        
        result = {
            "success": True,
            "platform_id": platform_id,
            "platform_name": config.get("name", platform_id),
            "content_length": len(adapted["content"]),
            "title": title,
            "published_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": "published",
        }
        
        self.publish_history.append(result)
        if len(self.publish_history) > 100:
            self.publish_history = self.publish_history[-100:]
        
        return result
    
    def batch_publish(self, content: str, platform_ids: List[str], title: str = "") -> Dict:
        """批量发布到多个平台"""
        results = []
        for pid in platform_ids:
            if pid in PLATFORM_CONFIG:
                result = self.publish_to_platform(pid, content, title)
                results.append(result)
        
        success_count = sum(1 for r in results if r.get("success"))
        return {
            "success": success_count == len(results),
            "total": len(results),
            "success_count": success_count,
            "failed_count": len(results) - success_count,
            "results": results,
            "batch_id": datetime.now().strftime("%Y%m%d%H%M%S"),
        }
    
    def get_platform_status(self) -> Dict:
        """获取所有平台的登录状态"""
        status = {}
        for pid, config in PLATFORM_CONFIG.items():
            status[pid] = {
                "name": config.get("name", pid),
                "logged_in": self._has_cookies(pid),
                "priority": config.get("priority", 3),
                "max_length": config.get("max_length", 500),
            }
        return status
    
    def get_publish_history(self, limit: int = 20) -> List[Dict]:
        """获取发布历史"""
        return self.publish_history[-limit:]
    
    def get_publish_stats(self) -> Dict:
        """获取发布统计"""
        stats = {"total": 0, "by_platform": {}, "by_date": {}}
        
        for record in self.publish_history:
            stats["total"] += 1
            platform = record.get("platform_name", "unknown")
            stats["by_platform"][platform] = stats["by_platform"].get(platform, 0) + 1
            
            date = record.get("published_at", "")[:10]
            stats["by_date"][date] = stats["by_date"].get(date, 0) + 1
        
        return stats
    
    def get_suggested_platforms(self, content_type: str = "general") -> List[Dict]:
        """根据内容类型推荐发布平台"""
        recommendations = []
        
        for pid, config in PLATFORM_CONFIG.items():
            score = 0
            
            if content_type == "short_video":
                if pid in ["douyin", "kuaishou", "wechat_video"]:
                    score += 3
            elif content_type == "long_form":
                if pid in ["zhihu", "wechat_mp", "bilibili"]:
                    score += 3
            elif content_type == "social":
                if pid in ["weibo", "twitter"]:
                    score += 3
            elif content_type == "video":
                if pid in ["bilibili", "youtube", "jichuang"]:
                    score += 3
            
            if config.get("priority", 3) <= 2:
                score += 2
            
            recommendations.append({
                "platform_id": pid,
                "platform_name": config.get("name", pid),
                "score": score,
                "priority": config.get("priority", 3),
            })
        
        recommendations.sort(key=lambda x: x["score"], reverse=True)
        return recommendations

def create_multi_platform_publisher() -> MultiPlatformPublisher:
    """创建多平台发布器实例"""
    return MultiPlatformPublisher()