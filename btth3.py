from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Optional
# Dùng để giới hạn lại có thể viết
from enum import Enum 

app = FastAPI()

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

class RoomStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    IN_USE = "IN_USE"
    MAINTENANCE = "MAINTENANCE"

class Slot(str, Enum):
    MORNING = "MORNING"
    AFTERNOON = "AFTERNOON"
    EVENING = "EVENING"

class RoomCreate(BaseModel):
    code: str
    name: str = Field(min_length=1)
    capacity: int = Field(gt=0)
    status: RoomStatus

class BookingCreate(BaseModel):
    room_id: int
    class_name: str = Field(min_length=1)
    student_count: int = Field(gt=0)
    date: str  
    slot: Slot

@app.get("/rooms")
def get_rooms(
    keyword: Optional[str] = None,
    status: Optional[RoomStatus] = None,
    min_capacity: Optional[int] = None
):
    result = rooms
    if keyword is not None:
        result = [
            r for r in result 
            if keyword.lower() in r["name"].lower() or keyword.lower() in r["code"].lower()
        ]

    if status is not None:
        result = [r for r in result if r["status"] == status]

    if min_capacity is not None:
        result = [r for r in result if r["capacity"] >= min_capacity]

    return result

@app.get("/rooms/{room_id}")
def get_room_detail(room_id: int):
    found = [r for r in rooms if r["id"] == room_id]
    if not found:
        return {"detail": "Room not found"}
    return found[0]

@app.post("/rooms")
def create_room(room_in: RoomCreate):
    if [r for r in rooms if r["code"].lower() == room_in.code.lower()]:
        return {"detail": "Mã phòng (code) đã tồn tại"}

    new_id = max([r["id"] for r in rooms]) + 1 if rooms else 1

    new_room = {
        "id": new_id,
        "code": room_in.code,
        "name": room_in.name,
        "capacity": room_in.capacity,
        "status": room_in.status
    }
    rooms.append(new_room)
    return new_room

@app.put("/rooms/{room_id}")
def update_room(room_id: int, room_in: RoomCreate):
    found = [r for r in rooms if r["id"] == room_id]
    if not found:
        return {"detail": "Room not found"}

    if [r for r in rooms if r["code"].lower() == room_in.code.lower() and r["id"] != room_id]:
        return {"detail": "Mã phòng (code) này đã được sử dụng cho phòng khác"}

    target_room = found[0]
    target_room.update({
        "code": room_in.code,
        "name": room_in.name,
        "capacity": room_in.capacity,
        "status": room_in.status
    })
    return target_room

@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):
    found = [r for r in rooms if r["id"] == room_id]
    if not found:
        return {"detail": "Room not found"}

    target_room = found[0]
    rooms.remove(target_room) 
    return {"message": "Xóa phòng thành công", "data": target_room}

@app.get("/room-bookings")
def get_bookings():
    return room_bookings

@app.post("/room-bookings")
def create_booking(booking_in: BookingCreate):
    found_rooms = [r for r in rooms if r["id"] == booking_in.room_id]
    if not found_rooms:
        return {"detail": "Room not found"}

    target_room = found_rooms[0]
    if target_room["status"] != RoomStatus.AVAILABLE:
        return {"detail": "Phòng không ở trạng thái sẵn sàng (AVAILABLE)"}
    if booking_in.student_count > target_room["capacity"]:
        return {"detail": f"Số lượng học viên vượt quá sức chứa của phòng ({target_room['capacity']})"}
    is_conflict = [
        b for b in room_bookings 
        if b["room_id"] == booking_in.room_id 
        and b["date"] == booking_in.date 
        and b["slot"] == booking_in.slot
    ]
    if is_conflict:
        return {"detail": "Phòng này đã được đặt trong ca và ngày được chọn"}
    new_id = max([b["id"] for b in room_bookings]) + 1 if room_bookings else 1

    new_booking = {
        "id": new_id,
        "room_id": booking_in.room_id,
        "class_name": booking_in.class_name,
        "student_count": booking_in.student_count,
        "date": booking_in.date,
        "slot": booking_in.slot
    }
    room_bookings.append(new_booking)
    return {"message": "Đặt lịch thành công", "data": new_booking}