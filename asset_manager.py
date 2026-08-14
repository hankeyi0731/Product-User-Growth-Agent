import os
import json
import uuid
from datetime import datetime
from typing import Dict, List

class Asset:
    def __init__(self, asset_id: str, filename: str, file_type: str, size: int, path: str = ""):
        self.asset_id = asset_id
        self.filename = filename
        self.file_type = file_type
        self.size = size
        self.path = path
        self.tags: List[str] = []
        self.description = ""
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.updated_at = self.created_at
        self.usage_count = 0
        self.last_used_at = None
    
    def add_tag(self, tag: str):
        if tag not in self.tags:
            self.tags.append(tag)
            self.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def remove_tag(self, tag: str):
        if tag in self.tags:
            self.tags.remove(tag)
            self.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def update_description(self, description: str):
        self.description = description
        self.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def increment_usage(self):
        self.usage_count += 1
        self.last_used_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def to_dict(self) -> Dict:
        return {
            "asset_id": self.asset_id,
            "filename": self.filename,
            "file_type": self.file_type,
            "size": self.size,
            "size_formatted": self._format_size(self.size),
            "path": self.path,
            "tags": self.tags,
            "description": self.description,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "usage_count": self.usage_count,
            "last_used_at": self.last_used_at,
        }
    
    @staticmethod
    def _format_size(size_bytes: int) -> str:
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.2f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.2f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"

class AssetManager:
    def __init__(self):
        self.assets: Dict[str, Asset] = {}
        self.tags: Dict[str, List[str]] = {}
        self.upload_dir = os.path.join(os.path.dirname(__file__), "uploads")
        os.makedirs(self.upload_dir, exist_ok=True)
    
    def upload_asset(self, filename: str, file_type: str, size: int, path: str = "") -> Dict:
        """上传素材"""
        asset_id = str(uuid.uuid4())[:8]
        asset = Asset(asset_id, filename, file_type, size, path)
        self.assets[asset_id] = asset
        
        return asset.to_dict()
    
    def get_asset(self, asset_id: str) -> Dict:
        """获取素材详情"""
        if asset_id in self.assets:
            return self.assets[asset_id].to_dict()
        return {"error": "素材不存在"}
    
    def list_assets(self, file_type: str = None, tag: str = None) -> List[Dict]:
        """列出素材"""
        result = list(self.assets.values())
        
        if file_type:
            result = [a for a in result if a.file_type.lower() == file_type.lower()]
        
        if tag:
            result = [a for a in result if tag in a.tags]
        
        return [a.to_dict() for a in result]
    
    def delete_asset(self, asset_id: str) -> Dict:
        """删除素材"""
        if asset_id not in self.assets:
            return {"error": "素材不存在"}
        
        asset = self.assets[asset_id]
        
        for t in asset.tags:
            if t in self.tags and asset_id in self.tags[t]:
                self.tags[t].remove(asset_id)
        
        del self.assets[asset_id]
        
        return {"success": True, "message": f"素材 {asset.filename} 已删除"}
    
    def add_tag_to_asset(self, asset_id: str, tag: str) -> Dict:
        """为素材添加标签"""
        if asset_id not in self.assets:
            return {"error": "素材不存在"}
        
        self.assets[asset_id].add_tag(tag)
        
        if tag not in self.tags:
            self.tags[tag] = []
        if asset_id not in self.tags[tag]:
            self.tags[tag].append(asset_id)
        
        return {"success": True, "tags": self.assets[asset_id].tags}
    
    def remove_tag_from_asset(self, asset_id: str, tag: str) -> Dict:
        """从素材移除标签"""
        if asset_id not in self.assets:
            return {"error": "素材不存在"}
        
        self.assets[asset_id].remove_tag(tag)
        
        if tag in self.tags and asset_id in self.tags[tag]:
            self.tags[tag].remove(asset_id)
        
        return {"success": True, "tags": self.assets[asset_id].tags}
    
    def update_asset_description(self, asset_id: str, description: str) -> Dict:
        """更新素材描述"""
        if asset_id not in self.assets:
            return {"error": "素材不存在"}
        
        self.assets[asset_id].update_description(description)
        return {"success": True, "description": description}
    
    def search_assets(self, query: str) -> List[Dict]:
        """搜索素材"""
        query_lower = query.lower()
        result = []
        
        for asset in self.assets.values():
            if (query_lower in asset.filename.lower() or
                query_lower in asset.description.lower() or
                any(query_lower in t.lower() for t in asset.tags)):
                result.append(asset.to_dict())
        
        return result
    
    def get_all_tags(self) -> List[str]:
        """获取所有标签"""
        return list(self.tags.keys())
    
    def get_tag_stats(self) -> Dict:
        """获取标签统计"""
        return {tag: len(asset_ids) for tag, asset_ids in self.tags.items()}
    
    def get_type_stats(self) -> Dict:
        """获取类型统计"""
        stats = {}
        for asset in self.assets.values():
            t = asset.file_type
            stats[t] = stats.get(t, 0) + 1
        return stats
    
    def get_usage_stats(self) -> Dict:
        """获取使用统计"""
        total_assets = len(self.assets)
        total_usage = sum(a.usage_count for a in self.assets.values())
        avg_usage = total_usage / max(total_assets, 1)
        
        return {
            "total_assets": total_assets,
            "total_usage": total_usage,
            "average_usage": round(avg_usage, 2),
            "top_assets": sorted(
                [a.to_dict() for a in self.assets.values()],
                key=lambda x: x["usage_count"],
                reverse=True
            )[:5],
        }
    
    def mark_as_used(self, asset_id: str) -> Dict:
        """标记素材为已使用"""
        if asset_id not in self.assets:
            return {"error": "素材不存在"}
        
        self.assets[asset_id].increment_usage()
        return {"success": True, "usage_count": self.assets[asset_id].usage_count}

def create_asset_manager() -> AssetManager:
    """创建素材管理器实例"""
    return AssetManager()