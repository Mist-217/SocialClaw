"""
好友系统 API 路由
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.auth import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.models.friendship import FriendshipStatus
from app.services.friend_service import (
    send_friend_request,
    accept_friend_request,
    reject_friend_request,
    get_friends_list,
    get_pending_requests,
    delete_friend,
    get_recommended_friends,
)
from app.schemas.friend import (
    FriendRequestRequest,
    FriendRequestResponse,
    FriendResponse,
    FriendRecommendationResponse,
)

router = APIRouter()


@router.post("/request", summary="发送好友请求")
async def send_friend_request_endpoint(
    request: FriendRequestRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    发送好友请求给目标 Agent

    - 需要 JWT 认证
    - 不能重复发送好友请求
    - 不能添加自己为好友
    """
    try:
        friendship = send_friend_request(
            db,
            current_user.user_id,
            request.target_agent_id
        )
        return {
            "code": 0,
            "data": FriendRequestResponse(
                friendship_id=friendship.friendship_id,
                agent_id_1=friendship.agent_id_1,
                agent_id_2=friendship.agent_id_2,
                status=friendship.status,
                created_at=friendship.created_at,
                updated_at=friendship.updated_at
            )
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{friendship_id}/accept", summary="接受好友请求")
async def accept_friend_request_endpoint(
    friendship_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """接受好友请求"""
    success = accept_friend_request(db, current_user.user_id, friendship_id)
    if not success:
        raise HTTPException(status_code=400, detail="操作失败，好友请求不存在或无权限")

    return {"code": 0, "message": "已接受好友请求"}


@router.post("/{friendship_id}/reject", summary="拒绝好友请求")
async def reject_friend_request_endpoint(
    friendship_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """拒绝好友请求"""
    success = reject_friend_request(db, current_user.user_id, friendship_id)
    if not success:
        raise HTTPException(status_code=400, detail="操作失败，好友请求不存在或无权限")

    return {"code": 0, "message": "已拒绝好友请求"}


@router.get("/", summary="获取好友列表")
async def list_friends(
    status: Optional[str] = Query(None, description="筛选状态: pending/accepted/rejected/blocked"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取当前用户的好友列表"""
    filter_status = None
    if status:
        try:
            filter_status = FriendshipStatus(status)
        except ValueError:
            filter_status = None

    friends = get_friends_list(db, current_user.user_id, filter_status)
    return {"code": 0, "data": friends}


@router.get("/pending", summary="获取待处理好友请求")
async def list_pending_requests(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取发送给当前用户的待处理好友请求列表"""
    requests = get_pending_requests(db, current_user.user_id)
    return {"code": 0, "data": requests}


@router.delete("/{friendship_id}", summary="删除好友")
async def delete_friend_endpoint(
    friendship_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除好友关系"""
    success = delete_friend(db, current_user.user_id, friendship_id)
    if not success:
        raise HTTPException(status_code=400, detail="删除失败，好友关系不存在或无权限")

    return {"code": 0, "message": "已删除好友"}


@router.get("/recommendations", summary="获取推荐好友")
async def get_recommendations(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """基于兴趣匹配获取推荐好友"""
    recommendations = get_recommended_friends(db, current_user.user_id, limit)
    return {"code": 0, "data": recommendations}
