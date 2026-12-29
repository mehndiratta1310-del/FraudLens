
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
import pandas as pd
import io
import uuid

from database import engine, get_db, Base, update_database
from models import Transaction
from ml.predict import score_dataframe


app = FastAPI(title="FraudLens")

Base.metadata.create_all(bind=engine)
update_database()


@app.get("/")
def home():
    return {
        "message": "FraudLens Backend is running"
    }


@app.post("/upload-csv")
async def upload_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed"
        )

    try:
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))

        if df.empty:
            raise HTTPException(
                status_code=400,
                detail="CSV file is empty"
            )

        # Identify Person 1's ML CSV format
        ml_columns = ["step", "type", "amount", "nameDest"]

        is_ml_csv = all(col in df.columns for col in ml_columns)

        transactions = []
        predictions = []

        if is_ml_csv:

            # Prepare data for ML prediction
            if "nameOrig" not in df.columns:
                df["nameOrig"] = ""

            df["amount"] = pd.to_numeric(
                df["amount"], errors="coerce"
            )

            df["step"] = pd.to_numeric(
                df["step"], errors="coerce"
            )

            if df["amount"].isnull().any() or df["step"].isnull().any():
                raise HTTPException(
                    status_code=400,
                    detail="Invalid amount or step values"
                )

            if (df["amount"] < 0).any():
                raise HTTPException(
                    status_code=400,
                    detail="Transaction amounts cannot be negative"
                )

            if (df["step"] % 1 != 0).any():
                raise HTTPException(
                    status_code=400,
                    detail="Step values must be whole numbers"
                )

            if df[["type", "nameDest"]].isnull().any().any():
                raise HTTPException(
                    status_code=400,
                    detail="Missing transaction type or destination"
                )

            # Run ML prediction on all transactions
            predictions = score_dataframe(df)

            # Save transactions and predictions
            for index, (_, row) in enumerate(df.iterrows()):

                prediction = predictions[index]

                transaction = Transaction(
                    transaction_id=(
                        str(row["transaction_id"])
                        if "transaction_id" in df.columns
                        and pd.notna(row.get("transaction_id"))
                        else str(uuid.uuid4())
                    ),
                    amount=float(row["amount"]),
                    timestamp=(
                        str(row["timestamp"])
                        if "timestamp" in df.columns
                        and pd.notna(row.get("timestamp"))
                        else None
                    ),
                    transaction_type=str(row["type"]),
                    step=int(row["step"]),
                    type=str(row["type"]),
                    nameOrig=str(row["nameOrig"]),
                    nameDest=str(row["nameDest"]),
                    risk_score=float(prediction["risk_score"]),
                    risk_label=str(prediction["risk_tier"])
                )

                transactions.append(transaction)

        else:

            # Preserve support for the original backend CSV format
            required_columns = [
                "transaction_id",
                "amount",
                "timestamp",
                "transaction_type"
            ]

            missing_columns = [
                col for col in required_columns if col not in df.columns
            ]

            if missing_columns:
                raise HTTPException(
                    status_code=400,
                    detail=f"Missing columns: {missing_columns}"
                )

            if df[required_columns].isnull().any().any():
                raise HTTPException(
                    status_code=400,
                    detail="CSV contains missing required values"
                )

            df["amount"] = pd.to_numeric(
                df["amount"], errors="coerce"
            )

            if df["amount"].isnull().any() or (df["amount"] < 0).any():
                raise HTTPException(
                    status_code=400,
                    detail="Invalid transaction amount"
                )

            for _, row in df.iterrows():

                transaction = Transaction(
                    transaction_id=str(row["transaction_id"]),
                    amount=float(row["amount"]),
                    timestamp=str(row["timestamp"]),
                    transaction_type=str(row["transaction_type"])
                )

                transactions.append(transaction)

        db.add_all(transactions)
        db.commit()

        return {
            "message": "CSV uploaded and saved successfully",
            "filename": file.filename,
            "total_transactions_saved": len(transactions),
            "ml_predictions_generated": is_ml_csv,
            "predictions": predictions
        }

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=f"Error processing CSV: {str(e)}"
        )

    finally:
        await file.close()


@app.get("/transactions")
def get_transactions(db: Session = Depends(get_db)):
    return db.query(Transaction).all()


@app.get("/transactions/{transaction_id}")
def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db)
):
    transaction = db.query(Transaction).filter(
        Transaction.transaction_id == transaction_id
    ).first()

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return transaction
