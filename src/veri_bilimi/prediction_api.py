import json

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import text

from veri_bilimi.db import engine
from veri_bilimi.predict import load_model, predict_booking
from veri_bilimi.schemas import PredictionRequest

router = APIRouter(tags=["Machine Learning"])


def register_model(connection, metadata, model_key):
    query = text("""
        INSERT INTO public.model_runs (
            model_key,
            model_name,
            metadata
        )
        VALUES (
            :model_key,
            :model_name,
            CAST(:metadata AS JSONB)
        )
        ON CONFLICT (model_key)
        DO NOTHING
    """)

    connection.execute(
        query,
        {
            "model_key": model_key,
            "model_name": metadata["best_model"],
            "metadata": json.dumps(metadata),
        },
    )


@router.post("/models/register")
def save_model_results():
    try:
        _, metadata, model_key = load_model()
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=503,
            detail="Egitilmis model bulunamadi.",
        ) from error

    with engine.begin() as connection:
        register_model(connection, metadata, model_key)

    return {
        "message": "Model sonuclari kaydedildi",
        "model": metadata["best_model"],
        "test_metrics": metadata["test_metrics"],
    }


@router.get("/models")
def get_model_results():
    try:
        _, metadata, _ = load_model()
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=503,
            detail="Egitilmis model bulunamadi.",
        ) from error

    return metadata


@router.post("/predict")
def predict(booking: PredictionRequest):
    booking_data = booking.model_dump(mode="json")

    try:
        result = predict_booking(booking_data)
        _, metadata, model_key = load_model()
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=503,
            detail="Egitilmis model bulunamadi.",
        ) from error

    query = text("""
        INSERT INTO public.predictions (
            model_key,
            input_data,
            prediction,
            cancellation_probability
        )
        VALUES (
            :model_key,
            CAST(:input_data AS JSONB),
            :prediction,
            :probability
        )
        RETURNING prediction_id
    """)

    with engine.begin() as connection:
        register_model(connection, metadata, model_key)

        prediction_id = connection.execute(
            query,
            {
                "model_key": model_key,
                "input_data": json.dumps(booking_data),
                "prediction": result["prediction"],
                "probability": result["cancellation_probability"],
            },
        ).scalar_one()

    return {
        "prediction_id": prediction_id,
        **result,
    }


@router.get("/predictions")
def get_predictions(
    limit: int = Query(default=20, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
):
    query = text("""
        SELECT
            p.prediction_id,
            m.model_name,
            p.input_data,
            p.prediction,
            p.cancellation_probability,
            p.created_at
        FROM public.predictions AS p
        JOIN public.model_runs AS m
            ON p.model_key = m.model_key
        ORDER BY p.prediction_id DESC
        LIMIT :limit
        OFFSET :offset
    """)

    with engine.connect() as connection:
        result = connection.execute(
            query,
            {"limit": limit, "offset": offset},
        )

        predictions = [dict(row) for row in result.mappings()]

    return {
        "count": len(predictions),
        "data": predictions,
    }
