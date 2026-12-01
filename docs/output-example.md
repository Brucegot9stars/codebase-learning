# Output Example

以下是报告中单条发现的最小示例。实际分析时必须使用真实仓库证据。

## 发现：外部调用有统一耗时埋点

| 结论 | Evidence ID | 证据 | 影响 | 置信度 | 如何验证 |
|---|---|---|---|---|---|
| 外部服务调用通过统一包装器记录耗时 | E-001 | `src/observability/timed-client.ts:TimedClient.request` | 可以统一定位慢调用 | confirmed | 查看指标导出端和面板查询 |

- **生命周期**：active
- **可达性**：active（由 `HttpClient` 注入路径确认）
- **机制**：包装器在请求前记录开始时间，在成功和异常路径计算 duration，并附加服务名和操作名。
- **值得学习**：把横切关注点集中在边界层，避免业务代码重复埋点。
- **代价/边界**：如果调用绕过包装器，指标会缺失；需要检查注册和依赖注入路径。
- **验证方式**：运行一条成功请求和一条超时请求，确认成功、异常、取消三条路径都产生指标。

## 证据索引示例

| ID | 报告章节 | 结论 | 证据 | 证据锚点 | 符号 | 生命周期 | 可达性 | 置信度 | 验证 |
|---|---|---|---|---|---|---|---|---|---|
| E-001 | `06-observability.md` | 统一记录外部调用耗时 | `src/observability/timed-client.ts` | `src/observability/timed-client.ts#L12-L40` | `TimedClient.request` | active | active | confirmed | 检查指标导出 |
