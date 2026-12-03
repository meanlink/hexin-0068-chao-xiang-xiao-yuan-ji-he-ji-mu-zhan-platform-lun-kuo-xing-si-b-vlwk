# 巢象 · 校园几何积木展台轮廓形似备案

曲湾数学教室给几何积木展台制作对照标本。教员靠肉眼叠放时，尺寸比例不同的同形件易错过，过厚的件又可能挤压展示套槽。叠影检查结果常散在拍照文件里。巢象把边图、厚度、谱特征和实际重叠读数连到同形卡。展件和数值为合成记录。

```sh
cp .env.example .env
docker compose up -d --build --wait
curl -fsS http://127.0.0.1:18497/health
docker compose exec -T backend python -m scripts.seed_demo
```

网关 18497、API 19497、数据库 17997。契约见 `/openapi.json`。通过 `POST /auth/login` 取 JWT。演示账号为 admin、operator、viewer，密码为用户名加 `-hexin-demo`。操作员搜索形似组，管理员量实际叠影及备案，旁观者查询。

1. 08:20 查 `/blocks/BASE-U/outline`，读四条模拟边和 5 mm 厚度。
2. 用 `POST /blocks/BASE-U/compare` 发起轮廓比较。
3. 从 `/jobs/{id}` 读 12 维谱特征的候选结果。两个方框均达到 1.0 的轮廓相似度。
4. 用 `GET /shape-searches/{id}` 核对厚薄。厚底件不能用于同槽影印对照。
5. 08:50 管理员复看薄底件表面。边位差大于 1.2 mm 的实测不可备案。
6. 提交 0.8 mm 实测和盖章号 `STEM-405` 到 `/overlay-proof`，保存课上对照组合。

补描轮廓走 `POST /blocks/{code}/retrace`，提交新边表，可带 `thickness_mm` 与 `survey_vertices`（沿原直边添加的量尺点，分段长度之和须等于原边）。仅换顶点编号或沿原直边添量尺点属于整饰：搜形分数与待盖章资格照旧。动实边长度、连接或厚度属于实改：轮廓版本递增，涉及该件的待盖章组合即刻失效（锚件搜索置 `voided`、候选组合置 `eligible=false`），须重新搜形与实测；改回原样同样要重算重测。补描与盖章同时提交时按入账先后串行办理。搜形按接单时（`accept_epoch`）的轮廓版本计算，迟出的过期分数不能放行盖章。已盖章组合在 `overlay_pairs` 留存盖章当时双方轮廓快照，`GET /shape-searches/{id}` 的 `pair_record` 仍可查到当时的两份轮廓。

边长按中位长度归一并计算带权图的归一化拉普拉斯谱。补齐特征尾部，附边长离散、加权度与边数，使用余弦 k 近邻比较。当单件图断开时不产出误导结果。门槛包括 0.96 相似度、厚差 0.6 mm 与实际叠影差 1.2 mm。服务使用 Nginx、FastAPI、worker、PostgreSQL、Redis。部署和本地连接在 `.env.example`，可在 backend 用 `uvicorn main:app`、`python -m core.queue_worker` 分别运行。许可证见 LICENSE。
