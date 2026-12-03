CREATE TABLE IF NOT EXISTS public.model_runs (
    model_key TEXT PRIMARY KEY,
    model_name TEXT NOT NULL,
    metadata JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS public.predictions (
    prediction_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    model_key TEXT NOT NULL REFERENCES public.model_runs(model_key),
    input_data JSONB NOT NULL,
    prediction INTEGER NOT NULL,
    cancellation_probability DOUBLE PRECISION NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CHECK (prediction IN (0, 1)),
    CHECK (cancellation_probability BETWEEN 0 AND 1)
);