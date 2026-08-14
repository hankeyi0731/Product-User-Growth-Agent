import os
import json
from datetime import datetime
from typing import Dict, List

class TeamMember:
    def __init__(self, user_id: str, name: str, email: str, role: str = "editor"):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.role = role
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.last_login = None
    
    def to_dict(self) -> Dict:
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at,
            "last_login": self.last_login,
        }

class TeamSpace:
    def __init__(self, space_id: str, name: str, description: str = ""):
        self.space_id = space_id
        self.name = name
        self.description = description
        self.members: Dict[str, TeamMember] = {}
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def add_member(self, member: TeamMember):
        self.members[member.user_id] = member
    
    def remove_member(self, user_id: str):
        if user_id in self.members:
            del self.members[user_id]
    
    def update_member_role(self, user_id: str, role: str):
        if user_id in self.members:
            self.members[user_id].role = role
    
    def to_dict(self) -> Dict:
        return {
            "space_id": self.space_id,
            "name": self.name,
            "description": self.description,
            "members": {uid: m.to_dict() for uid, m in self.members.items()},
            "member_count": len(self.members),
            "created_at": self.created_at,
        }

class TeamCollab:
    def __init__(self):
        self.spaces: Dict[str, TeamSpace] = {}
        self.members: Dict[str, TeamMember] = {}
        self.activities: List[Dict] = []
        self._space_id_counter = 1
        self._user_id_counter = 1
    
    def create_space(self, name: str, description: str = "") -> Dict:
        space_id = f"space_{self._space_id_counter}"
        self._space_id_counter += 1
        
        space = TeamSpace(space_id, name, description)
        self.spaces[space_id] = space
        
        self._log_activity("space_created", {"space_id": space_id, "name": name})
        
        return space.to_dict()
    
    def get_space(self, space_id: str) -> Dict:
        if space_id in self.spaces:
            return self.spaces[space_id].to_dict()
        return {"error": "空间不存在"}
    
    def list_spaces(self) -> List[Dict]:
        return [s.to_dict() for s in self.spaces.values()]
    
    def add_member_to_space(self, space_id: str, name: str, email: str, role: str = "editor") -> Dict:
        if space_id not in self.spaces:
            return {"error": "空间不存在"}
        
        user_id = f"user_{self._user_id_counter}"
        self._user_id_counter += 1
        
        member = TeamMember(user_id, name, email, role)
        self.spaces[space_id].add_member(member)
        self.members[user_id] = member
        
        self._log_activity("member_added", {
            "space_id": space_id,
            "user_id": user_id,
            "name": name,
            "role": role,
        })
        
        return member.to_dict()
    
    def remove_member_from_space(self, space_id: str, user_id: str) -> Dict:
        if space_id not in self.spaces:
            return {"error": "空间不存在"}
        
        space = self.spaces[space_id]
        if user_id not in space.members:
            return {"error": "成员不存在"}
        
        member = space.members[user_id]
        space.remove_member(user_id)
        
        self._log_activity("member_removed", {
            "space_id": space_id,
            "user_id": user_id,
            "name": member.name,
        })
        
        return {"success": True, "message": "成员已移除"}
    
    def update_member_role(self, space_id: str, user_id: str, role: str) -> Dict:
        if space_id not in self.spaces:
            return {"error": "空间不存在"}
        
        space = self.spaces[space_id]
        if user_id not in space.members:
            return {"error": "成员不存在"}
        
        old_role = space.members[user_id].role
        space.update_member_role(user_id, role)
        
        self._log_activity("role_updated", {
            "space_id": space_id,
            "user_id": user_id,
            "old_role": old_role,
            "new_role": role,
        })
        
        return {"success": True, "message": f"角色已更新为 {role}"}
    
    def get_member(self, user_id: str) -> Dict:
        if user_id in self.members:
            return self.members[user_id].to_dict()
        return {"error": "成员不存在"}
    
    def list_members(self, space_id: str = None) -> List[Dict]:
        if space_id:
            if space_id not in self.spaces:
                return []
            return [m.to_dict() for m in self.spaces[space_id].members.values()]
        return [m.to_dict() for m in self.members.values()]
    
    def _log_activity(self, action: str, details: Dict):
        activity = {
            "id": len(self.activities) + 1,
            "action": action,
            "details": details,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.activities.append(activity)
        if len(self.activities) > 100:
            self.activities = self.activities[-100:]
    
    def get_activities(self, space_id: str = None, limit: int = 20) -> List[Dict]:
        activities = self.activities
        if space_id:
            activities = [a for a in activities if a["details"].get("space_id") == space_id]
        return activities[-limit:]
    
    def get_space_stats(self, space_id: str) -> Dict:
        if space_id not in self.spaces:
            return {"error": "空间不存在"}
        
        space = self.spaces[space_id]
        role_counts = {}
        for member in space.members.values():
            role_counts[member.role] = role_counts.get(member.role, 0) + 1
        
        return {
            "space_id": space_id,
            "name": space.name,
            "member_count": len(space.members),
            "role_distribution": role_counts,
            "created_at": space.created_at,
        }

ROLES = {
    "admin": {"name": "管理员", "permissions": ["manage_users", "manage_content", "publish", "view_stats", "manage_settings"]},
    "editor": {"name": "编辑", "permissions": ["manage_content", "publish", "view_stats"]},
    "contributor": {"name": "贡献者", "permissions": ["manage_content"]},
    "viewer": {"name": "查看者", "permissions": ["view_stats"]},
}

def create_team_collab() -> TeamCollab:
    """创建团队协作实例"""
    return TeamCollab()