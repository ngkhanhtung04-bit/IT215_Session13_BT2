from fastapi import FastAPI, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone

from database import engine, Base, get_db
from models import BoardingSlot
from schemas import BoardingSlotCreate, BoardingSlotUpdate

Base.metadata.create_all(bind=engine)

app = FastAPI()


def response(status_code, message, error, data, path):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# =========================
# POST
# =========================

@app.post("/boarding-slots")
def create_slot(
    slot: BoardingSlotCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    try:

        exist = db.query(BoardingSlot).filter(
            BoardingSlot.slot_number == slot.slot_number
        ).first()

        if exist:
            raise HTTPException(
                status_code=400,
                detail="Slot number already exists"
            )

        new_slot = BoardingSlot(**slot.model_dump())

        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)

        return response(
            201,
            "Thêm khoang lưu trú thành công",
            None,
            new_slot,
            request.url.path
        )

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(400, "Slot number already exists")

    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal Server Error")


# =========================
# GET ALL
# =========================

@app.get("/boarding-slots")
def get_slots(
    request: Request,
    db: Session = Depends(get_db)
):

    slots = db.query(BoardingSlot).all()

    return response(
        200,
        "Lấy danh sách thành công",
        None,
        slots,
        request.url.path
    )


# =========================
# GET DETAIL
# =========================

@app.get("/boarding-slots/{slot_id}")
def get_slot(
    slot_id: int,
    request: Request,
    db: Session = Depends(get_db)
):

    slot = db.query(BoardingSlot).filter(
        BoardingSlot.id == slot_id
    ).first()

    if not slot:
        raise HTTPException(
            status_code=404,
            detail="Boarding slot not found"
        )

    return response(
        200,
        "Lấy chi tiết thành công",
        None,
        slot,
        request.url.path
    )


# =========================
# PUT
# =========================

@app.put("/boarding-slots/{slot_id}")
def update_slot(
    slot_id: int,
    slot_update: BoardingSlotUpdate,
    request: Request,
    db: Session = Depends(get_db)
):

    try:

        slot = db.query(BoardingSlot).filter(
            BoardingSlot.id == slot_id
        ).first()

        if not slot:
            raise HTTPException(
                status_code=404,
                detail="Boarding slot not found"
            )

        update_data = slot_update.model_dump(exclude_unset=True)

        if "slot_number" in update_data:

            duplicate = db.query(BoardingSlot).filter(
                BoardingSlot.slot_number == update_data["slot_number"],
                BoardingSlot.id != slot_id
            ).first()

            if duplicate:
                raise HTTPException(
                    status_code=400,
                    detail="Slot number already exists"
                )

        for key, value in update_data.items():
            setattr(slot, key, value)

        db.commit()
        db.refresh(slot)

        return response(
            200,
            "Cập nhật thành công",
            None,
            slot,
            request.url.path
        )

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal Server Error")


# =========================
# DELETE
# =========================

@app.delete("/boarding-slots/{slot_id}")
def delete_slot(
    slot_id: int,
    request: Request,
    db: Session = Depends(get_db)
):

    try:

        slot = db.query(BoardingSlot).filter(
            BoardingSlot.id == slot_id
        ).first()

        if not slot:
            raise HTTPException(
                status_code=404,
                detail="Boarding slot not found"
            )

        db.delete(slot)
        db.commit()

        return response(
            200,
            "Xóa khoang lưu trú thành công",
            None,
            None,
            request.url.path
        )

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal Server Error")