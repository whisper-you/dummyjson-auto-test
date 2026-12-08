# dummyjson 接口自动化测试 · 练习项目
被测系统：dummyjson.com（公开模拟 API），覆盖认证（登录 / 刷新 / 鉴权）和商品查询、购物车写入。与同级的 booker-auto-test 互补：那边练 restful-booker 的完整 CRUD 生命周期，这边练 **Bearer 鉴权、token 刷新、分页与搜索过滤**。

本地三步：`python -m venv .venv`；`.venv\Scripts\activate`（macOS/Linux: `source .venv/bin/activate`）；`pip install -r requirements.txt`；`pytest -v`（全量 18 条，无需浏览器）。

成果记录表（只填真实数字，简历就抄这里）：
| 日期 | 用例 | 通过 | 耗时 |
| 2026-12-08 | 全量 18 条（认证 7 + 商品 6 + 购物车 5） | 18 passed | 14.04s |

当前用例：18 条。
- 认证 7 条——正确凭据返回 accessToken + refreshToken；错误凭据返回 400 `Invalid credentials`（参数化 2 条）；携带 Bearer token 访问 `/auth/me` 返回本人信息；不带 token 被 401 拦截；用 refreshToken 换发新 token；无效 refreshToken 返回 403。
- 商品 6 条——分页参数生效且 id 不重复；相邻两页数据不重叠；关键字搜索命中；按分类过滤只返回该分类；单条商品字段完整；不存在的商品返回 404。
- 购物车 5 条——创建时金额与商品单价 × 数量一致；创建结果不落库（站点设计）；merge 更新在原数量上累加；删除返回 `isDeleted` 标记；更新不存在的购物车返回 404。

架构：
- `client/dummyjson_client.py`：接口客户端，URL 拼接、超时、`Authorization: Bearer` 头集中在这里；每个方法带 `@allure.step`，测试文件只写业务语义。
- `conftest.py`：session 级 `client` 和登录结果（整个会话只登录一次，token 有效期约 1 小时）；提供 `token`、`refresh_token`、`current_user` 三个派生 fixture；启动时自动写 `environment.properties`。
- `tests/`：三组用例，按认证 / 商品查询 / 购物车划分。

测试设计（测什么、不测什么、优先级与用例设计方法、已知限制）见 [TEST_DESIGN.md](TEST_DESIGN.md)。

和 restful-booker 的几处行为差异（都是实测结论）：
1. **写操作不落库**：dummyjson 是模拟接口，`POST /carts/add` 返回 201 和一个虚拟 id，但这个 id 再查是 404；`DELETE` 只在响应里返回 `isDeleted`、`deletedOn`。所以用例断言"接口应该返回什么"，不断言"数据库里剩下什么"。
2. **登录会下发 cookie**：客户端登录后主动清空 session cookie，鉴权统一走 Bearer 头。否则"不带 token"的用例会被残留 cookie 放行——这是开发过程中真实踩到的问题，`test_me_without_token_returns_401` 就是它的回归保护。
3. 错误凭据用 400 + `message` 表达失败，不是常见的 401；创建购物车成功返回 201 而不是 200。

Allure 报告：`pytest --alluredir=allure-results --clean-alluredir -v` 后 `allure serve allure-results`。一定要带 `--clean-alluredir`，否则新结果会追加到旧结果上，报告里出现重复用例。

报告里包含：业务步骤（客户端方法逐层展开）、按 epic/feature 分组（认证、商品查询、购物车）并标注 severity、环境信息（OS、Python、pytest、requests 版本、API 地址与登录用户）。

CI（.github/workflows/test.yml）：push、PR、每天 2:15 触发，安装依赖后跑全量，上传 allure-results。

接口地址可用环境变量 `DUMMYJSON_BASE_URL` 覆盖，默认 `https://dummyjson.com`。
