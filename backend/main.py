from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
import pandas as pd
import io

from database import engine, get_db, Base
from models import Transaction


app = FastAPI(title="fraudlens")

# Automatically create database tables
Base.metadata.create_all(bind=engine)


# Home route
@app.get("/")
def home():
    return {
        "message": "Fraud Detection Backend is running"
    }


# CSV Upload API
@app.post("/upload-csv")
async def upload_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    # Check file extension
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed"
        )

    try:
        # Read uploaded CSV
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))

        # Check empty file
        if df.empty:
            raise HTTPException(
                status_code=400,
                detail="CSV file is empty"
            )

        # Required columns
        required_columns = [
            "transaction_id",
            "amount",
            "timestamp",
            "transaction_type"
        ]

        # Check missing columns
        missing_columns = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:
            raise HTTPException(
                status_code=400,
                detail=f"Missing columns: {missing_columns}"
            )

        # Check missing values
        if df[required_columns].isnull().any().any():
            raise HTTPException(
                status_code=400,
                detail="CSV contains missing required values"
            )

        # Validate transaction IDs
        if (df["transaction_id"].astype(str).str.strip() == "").any():
            raise HTTPException(
                status_code=400,
                detail="Transaction IDs cannot be empty"
            )

        # Validate transaction amounts
        df["amount"] = pd.to_numeric(
            df["amount"], errors="coerce"
        )

        if df["amount"].isnull().any():
            raise HTTPException(
                status_code=400,
                detail="Invalid transaction amount"
            )

        if (df["amount"] < 0).any():
            raise HTTPException(
                status_code=400,
                detail="Transaction amounts cannot be negative"
            )

        # Convert CSV rows into database records
        transactions = []

        for _, row in df.iterrows():

            transaction = Transaction(
                transaction_id=str(row["transaction_id"]),
                amount=float(row["amount"]),
                timestamp=str(row["timestamp"]),
                transaction_type=str(row["transaction_type"])
            )

            transactions.append(transaction)

        # Save all transactions into database
        db.add_all(transactions)
        db.commit()

        return {
            "message": "CSV uploaded and saved successfully",
            "filename": file.filename,
            "total_transactions_saved": len(transactions)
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


# Retrieve all saved transactions
@app.get("/transactions")
def get_transactions(db: Session = Depends(get_db)):

    transactions = db.query(Transaction).all()

    return transactions


# Retrieve a particular transaction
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


