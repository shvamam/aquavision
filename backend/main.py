from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from api.routes import router
from database.db import DATA_DIR

app = FastAPI(title="AquaVision API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"],
                   allow_methods=["*"], allow_headers=["*"])
app.include_router(router)

class Images(StaticFiles):
    async def get_response(self, path, scope):
        if not path.endswith(".png"):  # jangan sajikan file database
            from fastapi import HTTPException
            raise HTTPException(404)
        return await super().get_response(path, scope)

app.mount("/outputs", Images(directory=DATA_DIR), name="outputs")
