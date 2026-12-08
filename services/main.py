from backend.main import app

from services.database import create_db_and_tables
from services.incidents.api import router as incidents_router
from services.reporting.router import router as reporting_router
from services.routers.agent import router as agent_router
from services.routers.inventory import router as inventory_router
from services.routers.knowledge import router as knowledge_router
from services.routers.telemetry import router as telemetry_router
from services.suppliers.api import router as suppliers_router
from services.task_api import router as task_api_router

app.include_router(agent_router)
app.include_router(inventory_router)
app.include_router(knowledge_router)
app.include_router(suppliers_router)
app.include_router(incidents_router)
app.include_router(telemetry_router)
app.include_router(reporting_router)
app.include_router(task_api_router)
app.router.on_startup.append(create_db_and_tables)

# Milestone 9: additive RFP routes and tables; existing contracts unchanged.
from services.rfp_intake.router import router as rfp_router
from services.rfp_intake.models import create_tables as create_rfp_tables
from services.database import engine as rfp_engine
app.include_router(rfp_router)
app.router.on_startup.append(lambda: create_rfp_tables(rfp_engine))

from services.rfp_generation.router import router as proposal_router
app.include_router(proposal_router)

from services.rfp_approval.router import router as approval_router
app.include_router(approval_router)

from services.realtime.notifications import router as notifications_router
app.include_router(notifications_router)
from services.realtime.chat import router as chat_router
from services.realtime.chat_store import create_tables as create_chat_tables
app.include_router(chat_router)
app.router.on_startup.append(lambda: create_chat_tables(rfp_engine))
