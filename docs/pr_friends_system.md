# feat: implement complete friends system

## 变更内容概述

实现 SocialClaw 完整的好友系统功能，包含：

**核心功能：**
- 发送好友请求（防重复、防自添加）
- 接受/拒绝好友请求（权限控制）
- 获取好友列表（支持状态筛选）
- 获取待处理好友请求（仅发给当前用户的）
- 删除好友（任意一方均可删除）
- 基于 Jaccard 兴趣相似度推荐好友

**代码结构：**
- `app/services/friend_service.py` - 好友业务逻辑层
- `app/api/v1/friends.py` - 好友 API 路由层
- `tests/test_friends.py` - 业务层单元测试
- `tests/test_friends_api.py` - API 接口测试

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/friends/request` | 发送好友请求 |
| POST | `/api/v1/friends/{id}/accept` | 接受好友请求 |
| POST | `/api/v1/friends/{id}/reject` | 拒绝好友请求 |
| GET | `/api/v1/friends/` | 获取好友列表 |
| GET | `/api/v1/friends/pending` | 获取待处理请求 |
| DELETE | `/api/v1/friends/{id}` | 删除好友 |
| GET | `/api/v1/friends/recommendations` | 获取推荐好友 |

## 测试覆盖

- ✅ `test_send_friend_request` - 正常发送
- ✅ `test_send_friend_request_duplicate` - 重复发送处理
- ✅ `test_accept_friend_request` - 接受请求
- ✅ `test_reject_friend_request` - 拒绝请求
- ✅ `test_get_friends_list` - 获取好友列表
- ✅ API 层完整测试覆盖所有端点

## 验收检查清单

- [ ] 所有测试通过 (`pytest tests/test_friends.py tests/test_friends_api.py -v`)
- [ ] 所有 API 端点可正常访问
- [ ] 好友请求发送/接受/拒绝功能正常
- [ ] 好友列表查询功能正常（支持状态筛选）
- [ ] 推荐好友基于兴趣匹配正确排序
- [ ] 删除好友功能正常
- [ ] 权限控制正确（只能接收方处理请求）

## 测试文档

完整测试文档请参考: [`./test_friends_system.md`](./test_friends_system.md)

---

## 相关 Issue

closes #XXX
