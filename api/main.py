from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from firebase_config import database


# ---------- APPLICATION ----------

app = FastAPI(
    title="MIoT Smart Greenhouse API",
    description="REST API for monitoring and controlling the MIoT greenhouse",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- DATA MODELS ----------

class Measurement(BaseModel):
    temp: float
    humidity: float
    waterTemp: float
    lum: float


class Command(BaseModel):
    fan: int = Field(ge=0, le=1)
    lamp: int = Field(ge=0, le=1)
    pump: int = Field(ge=0, le=1)


class Thresholds(BaseModel):
    temp: float = 30.0
    lum: float = 500.0
    soil: float = 30.0


# ---------- ROOT AND HEALTH ----------

@app.get("/")
def root():
    return {
        "message": "MIoT API is running",
        "status": "success",
        "version": "2.0.0"
    }


@app.get("/health")
def health_check():
    try:
        database.get()

        return {
            "status": "healthy",
            "firebase": "connected"
        }

    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Firebase unavailable: {str(e)}"
        )


# ---------- MEASUREMENTS ----------

@app.post("/data")
def receive_data(data: Measurement):
    try:
        record = data.model_dump()
        record["timestamp"] = datetime.now(timezone.utc).isoformat()

        database.child("measurements").push(record)

        return {
            "message": "Measurement stored successfully",
            "data": record
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/data")
def get_data(
    limit: int = Query(default=50, ge=1, le=500)
):
    try:
        result = (
            database.child("measurements")
            .order_by_key()
            .limit_to_last(limit)
            .get()
        )

        if not result:
            return {"measurements": []}

        measurements = [
            {"id": key, **value}
            for key, value in result.items()
        ]

        return {"measurements": measurements}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------- ACTUATOR COMMANDS ----------

@app.post("/command")
def send_command(command: Command):
    try:
        command_data = command.model_dump()
        command_data["timestamp"] = datetime.now(timezone.utc).isoformat()

        database.child("commands").set(command_data)

        return {
            "message": "Command stored successfully",
            "command": command_data
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/command")
def get_command():
    try:
        command = database.child("commands").get()

        if command is None:
            return {"command": None}

        return {"command": command}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------- THRESHOLDS ----------

@app.get("/thresholds")
def get_thresholds():
    try:
        thresholds = database.child("thresholds").get()

        if thresholds is None:
            thresholds = Thresholds().model_dump()
            database.child("thresholds").set(thresholds)

        return thresholds

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/thresholds")
def update_thresholds(thresholds: Thresholds):
    try:
        data = thresholds.model_dump()
        database.child("thresholds").set(data)

        return {
            "message": "Thresholds updated successfully",
            "thresholds": data
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
