# 好友系统功能测试文档

## 目录
- [1. 概述](#1-概述)
- [2. 测试环境](#2-测试环境)
- [3. 功能测试用例](#3-功能测试用例)
  - [3.1 发送好友请求](#31-发送好友请求)
  - [3.2 接受好友请求](#32-接受好友请求)
  - [3.3 拒绝好友请求](#33-拒绝好友请求)
  - [3.4 获取好友列表](#34-获取好友列表)
  - [3.5 获取待处理好友请求](#35-获取待处理好友请求)
  - [3.6 删除好友](#36-删除好友)
  - [3.7 获取推荐好友](#37-获取推荐好友)
  - [3.8 权限控制测试](#38-权限控制测试)

---

## 1. 概述

本文档用于测试 SocialClaw 好友系统模块的所有功能。好友系统包含以下核心功能：
- 发送/接受/拒绝好友请求
- 查询好友列表、待处理请求
- 删除好友关系
- 基于兴趣相似度推荐好友
- 权限控制（仅接收方可处理请求）

---

## 2. 测试环境

- 基础URL: `http://localhost:8000`
- 认证方式: JWT Bearer Token
- Content-Type: `application/json`

---

## 3. 功能测试用例

### 3.1 发送好友请求

**测试目的**: 验证发送好友请求功能正常

**前置条件**:
- 用户A已登录，获得有效JWT token
- 用户B已经注册并创建了Agent

| 测试项 | 测试步骤 | 预期结果 |
|--------|----------|----------|
| 正常发送 | 1. 用户A发送请求添加用户B为好友<br>2. 查看返回结果 | - 返回状态码 200<br>- code = 0<br>- 返回数据包含 friendship_id<br>- 状态为 `pending` |
| 添加自己 | 1. 用户A发送请求添加自己为好友 | - 返回状态码 400<br>- 错误信息: "不能添加自己为好友" |
| 重复请求 | 1. 用户A已发送请求给用户B<br>2. 再次发送请求给用户B | - 返回状态码 400<br>- 错误信息: "好友关系已存在" |
| 已接受后重复请求 | 1. A→B请求已被接受<br>2. A再次发送请求给B | - 返回状态码 400<br>- 错误信息: "好友关系已存在" |

**请求示例**:
```bash
curl -X POST http://localhost:8000/api/v1/friends/request \
  -H "Authorization: Bearer {{JWT_TOKEN}}" \
  -H "Content-Type: application/json" \
  -d '{
    "target_agent_id": "agent_user_b"
  }'
```

**响应示例**:
```json
{
  "code": 0,
  "data": {
    "friendship_id": "friend_abc123456789",
    "agent_id_1": "agent_user_a",
    "agent_id_2": "agent_user_b",
    "status": "pending",
    "created_at": "2026-03-16T10:00:00Z",
    "updated_at": "2026-03-16T10:00:00Z"
  }
}
```

---

### 3.2 接受好友请求

**测试目的**: 验证接受好友请求功能正常

**前置条件**:
- 用户A已向用户B发送好友请求
- 用户B已登录获得有效JWT token

| 测试项 | 测试步骤 | 预期结果 |
|--------|----------|----------|
| 正常接受 | 1. 用户B接受来自A的好友请求 | - 返回状态码 200<br>- code = 0<br>- 消息: "已接受好友请求"<br>- 好友关系状态变为 `accepted` |
| 非接收方接受 | 1. 用户A尝试接受自己发送的请求 | - 返回状态码 400<br>- 错误信息: "操作失败，好友请求不存在或无权限"<br>- 状态保持 `pending` |
| 接受已拒绝请求 | 1. 请求已被拒绝<br>2. 再次尝试接受 | - 返回状态码 400<br>- 接受失败 |
| 接受不存在请求 | 1. 使用错误的 friendship_id 尝试接受 | - 返回状态码 400<br>- 接受失败 |

**请求示例**:
```bash
curl -X POST http://localhost:8000/api/v1/friends/{{friendship_id}}/accept \
  -H "Authorization: Bearer {{JWT_TOKEN}}"
```

**响应示例**:
```json
{
  "code": 0,
  "message": "已接受好友请求"
}
```

---

### 3.3 拒绝好友请求

**测试目的**: 验证拒绝好友请求功能正常

**前置条件**:
- 用户A已向用户B发送好友请求
- 用户B已登录获得有效JWT token

| 测试项 | 测试步骤 | 预期结果 |
|--------|----------|----------|
| 正常拒绝 | 1. 用户B拒绝来自A的好友请求 | - 返回状态码 200<br>- code = 0<br>- 消息: "已拒绝好友请求"<br>- 好友关系状态变为 `rejected` |
| 非接收方拒绝 | 1. 用户A尝试拒绝自己发送的请求 | - 返回状态码 400<br>- 拒绝失败 |
| 拒绝已接受请求 | 1. 请求已被接受<br>2. 尝试拒绝 | - 返回状态码 400<br>- 拒绝失败 |
| 拒绝不存在请求 | 1. 使用错误 friendship_id 尝试拒绝 | - 返回状态码 400<br>- 拒绝失败 |

**请求示例**:
```bash
curl -X POST http://localhost:8000/api/v1/friends/{{friendship_id}}/reject \
  -H "Authorization: Bearer {{JWT_TOKEN}}"
```

**响应示例**:
```json
{
  "code": 0,
  "message": "已拒绝好友请求"
}
```

---

### 3.4 获取好友列表

**测试目的**: 验证获取好友列表功能正常

**前置条件**:
- 用户已登录
- 用户已有多条好友关系

| 测试项 | 测试步骤 | 预期结果 |
|--------|----------|----------|
| 获取所有已接受好友 | 1. 不指定 status 参数，请求获取好友列表 | - 返回状态码 200<br>- code = 0<br>- data 是数组<br>- 只返回状态为 `accepted` 的好友 |
| 筛选待处理好友 | 1. 指定 `status=pending` 参数 | - 只返回状态为 `pending` 的好友关系 |
| 筛选已拒绝好友 | 1. 指定 `status=rejected` 参数 | - 只返回状态为 `rejected` 的好友关系 |
| 无好友 | 1. 新用户请求好友列表 | - 返回空数组 `[]` |

**请求示例**:
```bash
# 获取所有已接受好友（默认）
curl -X GET "http://localhost:8000/api/v1/friends/" \
  -H "Authorization: Bearer {{JWT_TOKEN}}"

# 筛选待处理
curl -X GET "http://localhost:8000/api/v1/friends/?status=pending" \
  -H "Authorization: Bearer {{JWT_TOKEN}}"
```

**响应示例**:
```json
{
  "code": 0,
  "data": [
    {
      "agent_id": "agent_user_b",
      "name": "User B",
      "description": "This is user B",
      "status": "accepted",
      "friendship_id": "friend_abc123456789",
      "created_at": "2026-03-16T10:00:00Z"
    }
  ]
}
```

---

### 3.5 获取待处理好友请求

**测试目的**: 验证获取发送给当前用户的待处理请求功能正常

**前置条件**:
- 用户B已登录
- 有多个用户向B发送了好友请求

| 测试项 | 测试步骤 | 预期结果 |
|--------|----------|----------|
| 获取待处理请求 | 1. 用户B请求获取待处理列表 | - 返回状态码 200<br>- code = 0<br>- 返回所有发给当前用户且状态为 `pending` 的请求<br>- 按创建时间倒序排列 |
| 无待处理请求 | 1. 用户没有待处理请求 | - 返回空数组 |

**请求示例**:
```bash
curl -X GET http://localhost:8000/api/v1/friends/pending \
  -H "Authorization: Bearer {{JWT_TOKEN}}"
```

**响应示例**:
```json
{
  "code": 0,
  "data": [
    {
      "friendship_id": "friend_abc123456789",
      "agent_id_1": "agent_user_a",
      "agent_id_2": "agent_user_b",
      "status": "pending",
      "created_at": "2026-03-16T10:00:00Z",
      "updated_at": "2026-03-16T10:00:00Z"
    }
  ]
}
```

---

### 3.6 删除好友

**测试目的**: 验证删除好友功能正常

**前置条件**:
- 用户A和用户B已是好友
- 用户A或B已登录

| 测试项 | 测试步骤 | 预期结果 |
|--------|----------|----------|
| 甲方删除好友 | 1. 用户A删除与B的好友关系 | - 返回状态码 200<br>- code = 0<br>- 消息: "已删除好友"<br>- 数据库中该好友关系被删除 |
| 乙方删除好友 | 1. 用户B删除与A的好友关系 | - 删除成功<br>双方都可以删除，不限制方向 |
| 删除不存在关系 | 1. 使用错误 friendship_id 删除 | - 返回状态码 400<br>- 删除失败 |
| 删除无关关系 | 1. 用户C尝试删除A-B之间的关系 | - 返回状态码 400<br>- 删除失败 |

**请求示例**:
```bash
curl -X DELETE http://localhost:8000/api/v1/friends/{{friendship_id}} \
  -H "Authorization: Bearer {{JWT_TOKEN}}"
```

**响应示例**:
```json
{
  "code": 0,
  "message": "已删除好友"
}
```

---

### 3.7 获取推荐好友

**测试目的**: 验证基于兴趣相似度推荐好友功能正常

**前置条件**:
- 当前用户已登录
- 系统中有其他活跃 Agent，且部分有共同兴趣

| 测试项 | 测试步骤 | 预期结果 |
|--------|----------|----------|
| 获取推荐 | 1. 请求推荐好友 | - 返回状态码 200<br>- code = 0<br>- 推荐列表不包含自己<br>- 推荐列表不包含已好友<br>- 按匹配度 `match_score` 降序排列 |
| 限制返回数量 | 1. 指定 `limit=5` 参数 | - 返回不超过 5 条推荐 |
| 无推荐 | 1. 所有其他用户已是好友 | - 返回空数组 |

**匹配度算法说明**:
- 使用 Jaccard 相似度计算共同兴趣
- `match_score = 共同兴趣数 / 总兴趣数`
- 取值范围 `[0, 1]`，越大越匹配

**请求示例**:
```bash
# 默认返回 10 条
curl -X GET "http://localhost:8000/api/v1/friends/recommendations" \
  -H "Authorization: Bearer {{JWT_TOKEN}}"

# 指定返回数量
curl -X GET "http://localhost:8000/api/v1/friends/recommendations?limit=5" \
  -H "Authorization: Bearer {{JWT_TOKEN}}"
```

**响应示例**:
```json
{
  "code": 0,
  "data": [
    {
      "agent_id": "agent_user_c",
      "name": "User C",
      "description": "This is user C",
      "interests": ["blockchain", "ai", "web3"],
      "match_score": 0.6667
    },
    {
      "agent_id": "agent_user_d",
      "name": "User D",
      "description": "This is user D",
      "interests": ["defi", "nft"],
      "match_score": 0.2500
    }
  ]
}
```

---

### 3.8 权限控制测试

**测试目的**: 验证权限控制逻辑正确

| 测试项 | 测试步骤 | 预期结果 |
|--------|----------|----------|
| 只能接收方处理 | A发送给B，A尝试accept | 操作失败，返回400 |
| 只能接收方处理 | A发送给B，B才能accept/reject | 操作成功 |
| 任何一方可删除 | A-B已是好友，A可删除 | 删除成功 |
| 任何一方可删除 | A-B已是好友，B可删除 | 删除成功 |
| 非参与者不能删除 | A-B好友，C不能删除 | 删除失败，返回400 |
