import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .orchestrator import make_error, process
from .schemas.contract import ProcessRequest, ProcessResponse

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
log = logging.getLogger("docagent.api")

app = FastAPI(title="DocAgent API", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    msg = "; ".join(f"{'.'.join(str(p) for p in e['loc'] if p != 'body')}: {e['msg']}" for e in exc.errors())
    return JSONResponse(status_code=422,
                        content=make_error("VALIDATION_ERROR", msg).model_dump(mode="json"))


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/process", response_model=ProcessResponse)
async def api_process(req: ProcessRequest):
    try:
        return await process(req)
    except Exception:
        log.exception("Unhandled error in /api/process")
        return JSONResponse(status_code=500, content=make_error(
            "INTERNAL", "Erreur interne du serveur.", query=req.query).model_dump(mode="json"))
