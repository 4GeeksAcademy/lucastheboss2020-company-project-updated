# Source evidence index

Line references for the audit implementation. Named functions link the report to reproducible source evidence; they are not a claim that every possible execution path was tested.

## app/api/_auth.ts

- [app/api/_auth.ts:5](../../app/api/_auth.ts#L5) — `export function unauthorized(): Response {`
- [app/api/_auth.ts:9](../../app/api/_auth.ts#L9) — `export async function requireAuthentication(request: NextRequest): Promise<Response | undefined> {`

## app/api/incidents/analyze/route.ts

- [app/api/incidents/analyze/route.ts:91](../../app/api/incidents/analyze/route.ts#L91) — `export async function POST(request: NextRequest): Promise<Response> {`

## app/api/incidents/results/route.ts

- [app/api/incidents/results/route.ts:13](../../app/api/incidents/results/route.ts#L13) — `export async function GET(request: NextRequest): Promise<Response> {`

## app/api/incidents/results/export/route.ts

- [app/api/incidents/results/export/route.ts:12](../../app/api/incidents/results/export/route.ts#L12) — `export async function GET(request: NextRequest): Promise<Response> {`

## app/api/incidents/results/[id]/export/route.ts

- [app/api/incidents/results/[id]/export/route.ts:12](../../app/api/incidents/results/[id]/export/route.ts#L12) — `export async function GET(`

## app/register/page.tsx

- [app/register/page.tsx:1](../../app/register/page.tsx#L1) — `"use client";`

## app/auth/AuthProvider.tsx

- [app/auth/AuthProvider.tsx:43](../../app/auth/AuthProvider.tsx#L43) — `export function AuthProvider({ children }: { children: React.ReactNode }) {`
- [app/auth/AuthProvider.tsx:160](../../app/auth/AuthProvider.tsx#L160) — `export function useAuth(): AuthContextValue {`

## next.config.mjs

- [next.config.mjs:6](../../next.config.mjs#L6) — `async headers() {`

## backend/main.py

- [backend/main.py:65](../../backend/main.py#L65) — `allow_origins=[origin.strip().rstrip("/") for origin in os.getenv(`
- [backend/main.py:77](../../backend/main.py#L77) — `def health():`
- [backend/main.py:82](../../backend/main.py#L82) — `def login(payload: LoginRequest):`
- [backend/main.py:100](../../backend/main.py#L100) — `def me(user: dict = Depends(get_current_user)):`
- [backend/main.py:106](../../backend/main.py#L106) — `def register_user(payload: UserCreate):`
- [backend/main.py:119](../../backend/main.py#L119) — `def update_my_profile(payload: ProfileUpdate, user: dict = Depends(get_current_user)):`
- [backend/main.py:124](../../backend/main.py#L124) — `def forgot_password(payload: ForgotPasswordRequest):`
- [backend/main.py:149](../../backend/main.py#L149) — `def reset_password(payload: ResetPasswordRequest):`
- [backend/main.py:166](../../backend/main.py#L166) — `def change_password(`

## backend/auth.py

- [backend/auth.py:14](../../backend/auth.py#L14) — `def create_access_token(user_id: str) -> str:`
- [backend/auth.py:20](../../backend/auth.py#L20) — `def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:`
- [backend/auth.py:50](../../backend/auth.py#L50) — `def require_admin(user: dict = Depends(get_current_user)) -> dict:`

## backend/services.py

- [backend/services.py:9](../../backend/services.py#L9) — `def _now() -> str:`
- [backend/services.py:13](../../backend/services.py#L13) — `def public_user(record: dict) -> dict:`
- [backend/services.py:17](../../backend/services.py#L17) — `def get_user_by_id(user_id: str) -> dict | None:`
- [backend/services.py:21](../../backend/services.py#L21) — `def get_user_by_email(email: str) -> dict | None:`
- [backend/services.py:25](../../backend/services.py#L25) — `def create_user(payload: UserCreate, *, is_active: bool = True) -> dict:`
- [backend/services.py:42](../../backend/services.py#L42) — `def update_user(user_id: str, payload: UserUpdate) -> dict | None:`
- [backend/services.py:60](../../backend/services.py#L60) — `def delete_user(user_id: str) -> bool:`
- [backend/services.py:66](../../backend/services.py#L66) — `def get_profile(user_id: str) -> dict | None:`
- [backend/services.py:70](../../backend/services.py#L70) — `def update_profile(user_id: str, payload: ProfileUpdate) -> dict:`

## backend/password_resets.py

- [backend/password_resets.py:17](../../backend/password_resets.py#L17) — `class InvalidPasswordResetToken(ValueError):`
- [backend/password_resets.py:21](../../backend/password_resets.py#L21) — `def _now() -> datetime:`
- [backend/password_resets.py:25](../../backend/password_resets.py#L25) — `def _token_digest(token: str) -> str:`
- [backend/password_resets.py:29](../../backend/password_resets.py#L29) — `def invalidate_user_reset_tokens(user_id: str) -> None:`
- [backend/password_resets.py:40](../../backend/password_resets.py#L40) — `def create_reset_token(user_id: str) -> tuple[str, datetime]:`
- [backend/password_resets.py:75](../../backend/password_resets.py#L75) — `def redeem_reset_token(token: str, new_password: str) -> None:`

## backend/approve_user.py

- [backend/approve_user.py:11](../../backend/approve_user.py#L11) — `def approve(email):`

## backend/telemetry/auth_events.py

- [backend/telemetry/auth_events.py:20](../../backend/telemetry/auth_events.py#L20) — `def emit_login_succeeded(`
- [backend/telemetry/auth_events.py:39](../../backend/telemetry/auth_events.py#L39) — `def emit_login_failed(`
- [backend/telemetry/auth_events.py:56](../../backend/telemetry/auth_events.py#L56) — `def emit_registration_created(`
- [backend/telemetry/auth_events.py:77](../../backend/telemetry/auth_events.py#L77) — `def emit_registration_failed(`
- [backend/telemetry/auth_events.py:92](../../backend/telemetry/auth_events.py#L92) — `def emit_password_reset_requested(`
- [backend/telemetry/auth_events.py:107](../../backend/telemetry/auth_events.py#L107) — `def emit_password_reset_completed(`
- [backend/telemetry/auth_events.py:124](../../backend/telemetry/auth_events.py#L124) — `def emit_password_changed(`
- [backend/telemetry/auth_events.py:140](../../backend/telemetry/auth_events.py#L140) — `def emit_session_expired(`
- [backend/telemetry/auth_events.py:160](../../backend/telemetry/auth_events.py#L160) — `def emit_session_ended(`

## services/suppliers/api.py

- [services/suppliers/api.py:16](../../services/suppliers/api.py#L16) — `router = APIRouter(dependencies=[Depends(get_current_user)])`
- [services/suppliers/api.py:20](../../services/suppliers/api.py#L20) — `def list_suppliers(country: str = None, category: str = None):`
- [services/suppliers/api.py:30](../../services/suppliers/api.py#L30) — `def get_supplier(supplier_id: int):`
- [services/suppliers/api.py:38](../../services/suppliers/api.py#L38) — `def create_supplier(payload: SupplierInput):`
- [services/suppliers/api.py:46](../../services/suppliers/api.py#L46) — `def change_rate(supplier_id: int, payload: RateUpdate):`
- [services/suppliers/api.py:54](../../services/suppliers/api.py#L54) — `def change_status(supplier_id: int, payload: StatusUpdate):`
- [services/suppliers/api.py:62](../../services/suppliers/api.py#L62) — `def delete_supplier(supplier_id: int):`
- [services/suppliers/api.py:68](../../services/suppliers/api.py#L68) — `def list_categories():`

## services/incidents/api.py

- [services/incidents/api.py:8](../../services/incidents/api.py#L8) — `router = APIRouter(dependencies=[Depends(get_current_user)])`
- [services/incidents/api.py:13](../../services/incidents/api.py#L13) — `def list_analyses():`
- [services/incidents/api.py:19](../../services/incidents/api.py#L19) — `def get_analysis_result(analysis_id: str):`
- [services/incidents/api.py:31](../../services/incidents/api.py#L31) — `def create_analysis_result(payload: AnalysisCreateRequest):`
- [services/incidents/api.py:37](../../services/incidents/api.py#L37) — `def export_analysis_csv(analysis_id: str):`

## services/incidents/manager_api.py

- [services/incidents/manager_api.py:27](../../services/incidents/manager_api.py#L27) — `router = APIRouter()`
- [services/incidents/manager_api.py:45](../../services/incidents/manager_api.py#L45) — `def _validation_response(error: ValidationError) -> JSONResponse:`
- [services/incidents/manager_api.py:54](../../services/incidents/manager_api.py#L54) — `def _internal_error() -> JSONResponse:`
- [services/incidents/manager_api.py:62](../../services/incidents/manager_api.py#L62) — `async def _json_body(request: Request) -> dict[str, Any] | JSONResponse:`
- [services/incidents/manager_api.py:79](../../services/incidents/manager_api.py#L79) — `def list_manager_incidents(`
- [services/incidents/manager_api.py:100](../../services/incidents/manager_api.py#L100) — `async def create_manager_incident(`
- [services/incidents/manager_api.py:128](../../services/incidents/manager_api.py#L128) — `def get_manager_summary(_user: dict = Depends(get_current_user)):`
- [services/incidents/manager_api.py:136](../../services/incidents/manager_api.py#L136) — `def get_manager_incident(`
- [services/incidents/manager_api.py:153](../../services/incidents/manager_api.py#L153) — `async def update_manager_incident_status(`

## services/routers/telemetry.py

- [services/routers/telemetry.py:67](../../services/routers/telemetry.py#L67) — `router = APIRouter(tags=["telemetry"])`
- [services/routers/telemetry.py:76](../../services/routers/telemetry.py#L76) — `async def get_telemetry_report(`
- [services/routers/telemetry.py:153](../../services/routers/telemetry.py#L153) — `async def ingest_telemetry_batch(request: Request) -> JSONResponse:`

## services/routers/inventory.py

- [services/routers/inventory.py:34](../../services/routers/inventory.py#L34) — `router = APIRouter(prefix="/inventory", tags=["inventory"])`
- [services/routers/inventory.py:37](../../services/routers/inventory.py#L37) — `def _current_stock(session: Session, sku_id: int, warehouse: str) -> int:`
- [services/routers/inventory.py:53](../../services/routers/inventory.py#L53) — `def _sku_response(session: Session, sku: SKU) -> SKURead:`
- [services/routers/inventory.py:57](../../services/routers/inventory.py#L57) — `def _ensure_sku_warehouse(sku: SKU, warehouse: str) -> None:`
- [services/routers/inventory.py:65](../../services/routers/inventory.py#L65) — `def _log_database_error(operation: str, error: SQLAlchemyError) -> None:`
- [services/routers/inventory.py:70](../../services/routers/inventory.py#L70) — `def list_products(`
- [services/routers/inventory.py:103](../../services/routers/inventory.py#L103) — `def create_product(`
- [services/routers/inventory.py:127](../../services/routers/inventory.py#L127) — `def get_product(`
- [services/routers/inventory.py:143](../../services/routers/inventory.py#L143) — `def create_inbound_order(`
- [services/routers/inventory.py:181](../../services/routers/inventory.py#L181) — `def create_outbound_order(`

## services/task_api.py

- [services/task_api.py:37](../../services/task_api.py#L37) — `router = APIRouter(prefix="/tasks", tags=["tasks"])`
- [services/task_api.py:45](../../services/task_api.py#L45) — `def get_task_status(`

## services/security/task_access.py

- [services/security/task_access.py:11](../../services/security/task_access.py#L11) — `def _key(task_id):`
- [services/security/task_access.py:15](../../services/security/task_access.py#L15) — `def _owner(user):`
- [services/security/task_access.py:22](../../services/security/task_access.py#L22) — `def register_task(task_id, user):`
- [services/security/task_access.py:32](../../services/security/task_access.py#L32) — `def require_task_owner(task_id, user):`

## services/reporting/router.py

- [services/reporting/router.py:40](../../services/reporting/router.py#L40) — `router = APIRouter(prefix="/reporting", tags=["reporting"])`
- [services/reporting/router.py:48](../../services/reporting/router.py#L48) — `def get_weekly_performance(`
- [services/reporting/router.py:113](../../services/reporting/router.py#L113) — `def get_latest_pipeline_run(`
- [services/reporting/router.py:141](../../services/reporting/router.py#L141) — `def trigger_pipeline_run(`

## services/celery_app.py

- [services/celery_app.py:1](../../services/celery_app.py#L1) — `"""Standalone Celery application for TrackFlow background workers."""`

## services/security/rate_limit.py

- [services/security/rate_limit.py:28](../../services/security/rate_limit.py#L28) — `def get_redis():`
- [services/security/rate_limit.py:35](../../services/security/rate_limit.py#L35) — `def check_budget(subject, bucket):`
- [services/security/rate_limit.py:56](../../services/security/rate_limit.py#L56) — `async def require_model_budget(request: Request, user: dict = Depends(get_current_user)):`

## services/security/model_boundary.py

- [services/security/model_boundary.py:8](../../services/security/model_boundary.py#L8) — `class UnsafeModelContent(ValueError):`
- [services/security/model_boundary.py:12](../../services/security/model_boundary.py#L12) — `def validate_external(value, *, operation):`

## services/security/audit.py

- [services/security/audit.py:16](../../services/security/audit.py#L16) — `OPERATIONS = {"agent", "knowledge", "rfp", "intake_model", "proposal_model", "human_approval", "reporting"}`
- [services/security/audit.py:22](../../services/security/audit.py#L22) — `def record(operation, outcome, reason, *, correlation=None):`
- [services/security/audit.py:34](../../services/security/audit.py#L34) — `def workflow(operation):`

## services/rfp_intake/router.py

- [services/rfp_intake/router.py:14](../../services/rfp_intake/router.py#L14) — `router = APIRouter(prefix="/rfp", tags=["RFP intake"])`
- [services/rfp_intake/router.py:19](../../services/rfp_intake/router.py#L19) — `def get_store():`
- [services/rfp_intake/router.py:23](../../services/rfp_intake/router.py#L23) — `def owner(user):`
- [services/rfp_intake/router.py:30](../../services/rfp_intake/router.py#L30) — `def dispatch(ticket_id):`
- [services/rfp_intake/router.py:36](../../services/rfp_intake/router.py#L36) — `def enqueue(store, ticket_id):`
- [services/rfp_intake/router.py:50](../../services/rfp_intake/router.py#L50) — `async def upload(`
- [services/rfp_intake/router.py:92](../../services/rfp_intake/router.py#L92) — `def list_tickets(`
- [services/rfp_intake/router.py:102](../../services/rfp_intake/router.py#L102) — `def get_ticket(ticket_id: UUID, user: dict = Depends(get_current_user), store: Store = Depends(get_store)):`
- [services/rfp_intake/router.py:110](../../services/rfp_intake/router.py#L110) — `def retry_ticket(ticket_id: UUID, user: dict = Depends(get_current_user), store: Store = Depends(get_store)):`

## services/rfp_intake/store.py

- [services/rfp_intake/store.py:10](../../services/rfp_intake/store.py#L10) — `class Store:`

## services/rfp_generation/store.py

- [services/rfp_generation/store.py:11](../../services/rfp_generation/store.py#L11) — `class SupersededRun(RuntimeError):`
- [services/rfp_generation/store.py:15](../../services/rfp_generation/store.py#L15) — `class ProposalStore:`

## services/rfp_approval/store.py

- [services/rfp_approval/store.py:12](../../services/rfp_approval/store.py#L12) — `class ApprovalError(ValueError):`
- [services/rfp_approval/store.py:18](../../services/rfp_approval/store.py#L18) — `class ApprovalStore:`

## services/agent_harness/policy.py

- [services/agent_harness/policy.py:28](../../services/agent_harness/policy.py#L28) — `def normalize(text):`
- [services/agent_harness/policy.py:57](../../services/agent_harness/policy.py#L57) — `def country_mentions(text):`
- [services/agent_harness/policy.py:63](../../services/agent_harness/policy.py#L63) — `def references(text):`
- [services/agent_harness/policy.py:76](../../services/agent_harness/policy.py#L76) — `class AgentHarness:`

## services/agent_harness/tools.py

- [services/agent_harness/tools.py:14](../../services/agent_harness/tools.py#L14) — `class GetIncidentArgs(BaseModel):`
- [services/agent_harness/tools.py:20](../../services/agent_harness/tools.py#L20) — `class UpdateIncidentArgs(GetIncidentArgs):`
- [services/agent_harness/tools.py:22](../../services/agent_harness/tools.py#L22) — `class CreateIncidentArgs(BaseModel):`
- [services/agent_harness/tools.py:29](../../services/agent_harness/tools.py#L29) — `class InventoryArgs(BaseModel):`
- [services/agent_harness/tools.py:39](../../services/agent_harness/tools.py#L39) — `class ToolEnvelope(BaseModel):`
- [services/agent_harness/tools.py:61](../../services/agent_harness/tools.py#L61) — `def explicit_write_intent(question,name):`
- [services/agent_harness/tools.py:70](../../services/agent_harness/tools.py#L70) — `def authorize_arguments(harness,name,arguments,ctx):`
- [services/agent_harness/tools.py:110](../../services/agent_harness/tools.py#L110) — `def secure_tools(discovered,harness,ctx,*,on_result=None):`

## services/agent_harness/observability.py

- [services/agent_harness/observability.py:9](../../services/agent_harness/observability.py#L9) — `class GuardrailEvents:`

## data/pipelines/rfp_intake/ingestion.py

- [data/pipelines/rfp_intake/ingestion.py:12](../../data/pipelines/rfp_intake/ingestion.py#L12) — `class DocumentError(ValueError):`
- [data/pipelines/rfp_intake/ingestion.py:16](../../data/pipelines/rfp_intake/ingestion.py#L16) — `def convert_pdf(path):`
- [data/pipelines/rfp_intake/ingestion.py:40](../../data/pipelines/rfp_intake/ingestion.py#L40) — `def readability(text):`

## data/pipelines/rfp_intake/approval_graph.py

- [data/pipelines/rfp_intake/approval_graph.py:21](../../data/pipelines/rfp_intake/approval_graph.py#L21) — `def checkpoint_saver(engine):`
- [data/pipelines/rfp_intake/approval_graph.py:60](../../data/pipelines/rfp_intake/approval_graph.py#L60) — `class ApprovalState(TypedDict, total=False):`
- [data/pipelines/rfp_intake/approval_graph.py:67](../../data/pipelines/rfp_intake/approval_graph.py#L67) — `def department_approval_graph(store, ticket_id, department, token, saver, model=None):`
- [data/pipelines/rfp_intake/approval_graph.py:157](../../data/pipelines/rfp_intake/approval_graph.py#L157) — `def process_approval(store, ticket_id, department, model=None):`

## mcps/server.py

- [mcps/server.py:49](../../mcps/server.py#L49) — `class ToolError(BaseModel):`
- [mcps/server.py:55](../../mcps/server.py#L55) — `class ToolResult(BaseModel):`
- [mcps/server.py:65](../../mcps/server.py#L65) — `def _error(code: str, message: str, status_code: int) -> ToolResult:`
- [mcps/server.py:69](../../mcps/server.py#L69) — `class ToolScopeMiddleware:`
- [mcps/server.py:197](../../mcps/server.py#L197) — `class ProtectedResourceMetadataApp:`
- [mcps/server.py:264](../../mcps/server.py#L264) — `def create_mcp_app(`
- [mcps/server.py:463](../../mcps/server.py#L463) — `def main() -> None:`

## mcps/backend.py

- [mcps/backend.py:14](../../mcps/backend.py#L14) — `class BackendToolError(RuntimeError):`
- [mcps/backend.py:23](../../mcps/backend.py#L23) — `class TrackFlowBackendClient:`

## mcps/config.py

- [mcps/config.py:10](../../mcps/config.py#L10) — `class MCPConfigurationError(RuntimeError):`
- [mcps/config.py:22](../../mcps/config.py#L22) — `def _required_url(name: str) -> str:`
- [mcps/config.py:35](../../mcps/config.py#L35) — `class MCPSettings:`

## scripts/audit_security_sources.py

- [scripts/audit_security_sources.py:20](../../scripts/audit_security_sources.py#L20) — `def inspect_text(name, text):`
- [scripts/audit_security_sources.py:45](../../scripts/audit_security_sources.py#L45) — `def audit(root):`
- [scripts/audit_security_sources.py:69](../../scripts/audit_security_sources.py#L69) — `def main():`

## scripts/harden_codespace.sh

- [scripts/harden_codespace.sh:1](../../scripts/harden_codespace.sh#L1) — `#!/usr/bin/env bash`

