import os
import json
from datetime import datetime, timedelta
from typing import Dict, List
import random

class AnalyticsDashboard:
    def __init__(self):
        self.metrics: List[Dict] = []
        self.platform_data: Dict[str, List[Dict]] = {}
        self.content_performance: List[Dict] = []
    
    def add_metric(self, metric_type: str, value: float, unit: str = "", platform: str = "", content_id: str = ""):
        """添加指标数据"""
        metric = {
            "id": len(self.metrics) + 1,
            "type": metric_type,
            "value": value,
            "unit": unit,
            "platform": platform,
            "content_id": content_id,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.metrics.append(metric)
        
        if platform not in self.platform_data:
            self.platform_data[platform] = []
        self.platform_data[platform].append(metric)
    
    def generate_fake_data(self):
        """生成模拟数据用于演示"""
        platforms = ["抖音", "小红书", "微博", "知乎", "B站", "视频号"]
        
        for i in range(7):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            for platform in platforms:
                self.add_metric("views", random.randint(500, 5000), "次", platform)
                self.add_metric("likes", random.randint(50, 500), "次", platform)
                self.add_metric("comments", random.randint(10, 100), "条", platform)
                self.add_metric("shares", random.randint(5, 50), "次", platform)
    
    def get_overview_stats(self) -> Dict:
        """获取概览统计"""
        total_views = sum(m["value"] for m in self.metrics if m["type"] == "views")
        total_likes = sum(m["value"] for m in self.metrics if m["type"] == "likes")
        total_comments = sum(m["value"] for m in self.metrics if m["type"] == "comments")
        total_shares = sum(m["value"] for m in self.metrics if m["type"] == "shares")
        
        return {
            "total_views": int(total_views),
            "total_likes": int(total_likes),
            "total_comments": int(total_comments),
            "total_shares": int(total_shares),
            "engagement_rate": round((total_likes + total_comments + total_shares) / max(total_views, 1) * 100, 2),
            "metric_count": len(self.metrics),
            "data_since": self.metrics[0]["timestamp"] if self.metrics else "无数据",
        }
    
    def get_platform_stats(self, platform: str = None) -> Dict:
        """获取平台统计"""
        if platform:
            data = self.platform_data.get(platform, [])
        else:
            data = self.metrics
        
        by_platform = {}
        for m in data:
            p = m.get("platform", "unknown")
            if p not in by_platform:
                by_platform[p] = {"views": 0, "likes": 0, "comments": 0, "shares": 0}
            if m["type"] == "views":
                by_platform[p]["views"] += m["value"]
            elif m["type"] == "likes":
                by_platform[p]["likes"] += m["value"]
            elif m["type"] == "comments":
                by_platform[p]["comments"] += m["value"]
            elif m["type"] == "shares":
                by_platform[p]["shares"] += m["value"]
        
        return by_platform
    
    def get_trend_data(self, days: int = 7) -> Dict:
        """获取趋势数据"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        trend = {}
        for i in range(days):
            date = (end_date - timedelta(days=i)).strftime("%Y-%m-%d")
            trend[date] = {"views": 0, "likes": 0, "comments": 0, "shares": 0}
        
        for m in self.metrics:
            date = m["timestamp"][:10]
            if date in trend:
                if m["type"] == "views":
                    trend[date]["views"] += m["value"]
                elif m["type"] == "likes":
                    trend[date]["likes"] += m["value"]
                elif m["type"] == "comments":
                    trend[date]["comments"] += m["value"]
                elif m["type"] == "shares":
                    trend[date]["shares"] += m["value"]
        
        sorted_dates = sorted(trend.keys())
        return {
            "labels": sorted_dates,
            "views": [int(trend[d]["views"]) for d in sorted_dates],
            "likes": [int(trend[d]["likes"]) for d in sorted_dates],
            "comments": [int(trend[d]["comments"]) for d in sorted_dates],
            "shares": [int(trend[d]["shares"]) for d in sorted_dates],
        }
    
    def get_top_content(self, limit: int = 10) -> List[Dict]:
        """获取表现最好的内容"""
        content_stats = {}
        for m in self.metrics:
            cid = m.get("content_id", "")
            if not cid:
                continue
            if cid not in content_stats:
                content_stats[cid] = {"views": 0, "likes": 0, "comments": 0, "shares": 0}
            if m["type"] == "views":
                content_stats[cid]["views"] += m["value"]
            elif m["type"] == "likes":
                content_stats[cid]["likes"] += m["value"]
            elif m["type"] == "comments":
                content_stats[cid]["comments"] += m["value"]
            elif m["type"] == "shares":
                content_stats[cid]["shares"] += m["value"]
        
        top = []
        for cid, stats in content_stats.items():
            engagement = (stats["likes"] + stats["comments"] + stats["shares"]) / max(stats["views"], 1) * 100
            top.append({
                "content_id": cid,
                **stats,
                "engagement_rate": round(engagement, 2),
            })
        
        top.sort(key=lambda x: x["views"], reverse=True)
        return top[:limit]
    
    def get_engagement_metrics(self) -> Dict:
        """获取互动指标"""
        total_views = sum(m["value"] for m in self.metrics if m["type"] == "views")
        total_likes = sum(m["value"] for m in self.metrics if m["type"] == "likes")
        total_comments = sum(m["value"] for m in self.metrics if m["type"] == "comments")
        total_shares = sum(m["value"] for m in self.metrics if m["type"] == "shares")
        
        if total_views == 0:
            return {
                "like_rate": 0,
                "comment_rate": 0,
                "share_rate": 0,
                "total_engagement_rate": 0,
            }
        
        return {
            "like_rate": round(total_likes / total_views * 100, 2),
            "comment_rate": round(total_comments / total_views * 100, 2),
            "share_rate": round(total_shares / total_views * 100, 2),
            "total_engagement_rate": round((total_likes + total_comments + total_shares) / total_views * 100, 2),
        }
    
    def export_data(self, format_type: str = "json") -> str:
        """导出数据"""
        data = {
            "overview": self.get_overview_stats(),
            "platform_stats": self.get_platform_stats(),
            "trend": self.get_trend_data(),
            "top_content": self.get_top_content(),
            "engagement": self.get_engagement_metrics(),
            "export_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        
        if format_type == "json":
            return json.dumps(data, ensure_ascii=False, indent=2)
        elif format_type == "csv":
            lines = ["日期,平台,浏览量,点赞数,评论数,分享数"]
            trend = self.get_trend_data()
            for i, date in enumerate(trend["labels"]):
                for platform, stats in self.get_platform_stats().items():
                    lines.append(f"{date},{platform},{trend['views'][i]},{trend['likes'][i]},{trend['comments'][i]},{trend['shares'][i]}")
            return "\n".join(lines)
        
        return json.dumps(data, ensure_ascii=False)

def create_dashboard() -> AnalyticsDashboard:
    """创建数据驾驶舱实例"""
    dashboard = AnalyticsDashboard()
    dashboard.generate_fake_data()
    return dashboard