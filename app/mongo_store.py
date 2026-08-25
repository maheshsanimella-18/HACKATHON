from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Any

from dotenv import load_dotenv
from pymongo import MongoClient

from app.auth import hash_password


load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

MONGO_URI = os.getenv("MONGO_URI", "")
MONGO_DATABASE = os.getenv("MONGO_DATABASE", "urbanpulse")


class MongoStore:
    """Single MongoDB repository for authorities, pincode routing, complaints, and GIS defects."""

    def __init__(self) -> None:
        self._client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=1500) if MONGO_URI else None
        self._database = self._client[MONGO_DATABASE] if self._client else None
        self._memory: dict[str, list[dict[str, Any]]] = {
            "authorities": [], "contractors": [], "pincode_areas": [], "complaints": [], "defects": [],
        }
        self._next_id = 1

    @property
    def demo_mode(self) -> bool:
        return self._database is None

    def collection(self, name: str):
        return self._database[name] if self._database is not None else _MemoryCollection(self._memory[name])

    def init(self) -> None:
        if self._database is not None:
            try:
                self._client.admin.command("ping")
            except Exception:
                self._client.close()
                self._client = None
                self._database = None
                return
            self.collection("authorities").create_index("email", unique=True)
            self.collection("pincode_areas").create_index("pincode", unique=True)
            self.collection("complaints").create_index("complaint_id", unique=True)
            self.collection("complaints").create_index([("pincode", 1), ("status", 1), ("created_at", -1)])
            self.collection("complaints").create_index([("location_point", "2dsphere")])
            self.collection("defects").create_index([("latitude", 1), ("longitude", 1)])

    def seed(self) -> dict:
        authorities = self.collection("authorities")
        if not authorities.find_one({"email": "roads.ward12@example.gov.in"}):
            authorities.insert_one({
                "authority_id": "AUTH001", "authority_name": "Vijayawada Municipal Corporation",
                "department": "Roads & Engineering", "contact_person": "Public Works Desk",
                "email": "roads.ward12@example.gov.in", "phone": "+91-866-000-0012",
                "office_address": "Vijayawada Municipal Office", "city": "Vijayawada",
                "district": "NTR", "state": "Andhra Pradesh", "active": True,
                "complaint_types": ["Pothole", "Road Damage", "Drainage", "Waterlogging", "Flooding"],
                "username": "city_ops", "password_hash": hash_password("urbanpulse-demo"),
                "created_at": datetime.now(timezone.utc), "updated_at": datetime.now(timezone.utc),
            })
        if not authorities.find_one({"email": "roads.ward12@example.gov.in"}):
            return {"status": "seed_failed"}
        contractors = self.collection("contractors")
        if not contractors.find_one({"email": "contact@metrofix.com"}):
            contractors.insert_one({
                "contractor_id": "CONTRACTOR001", "company_name": "MetroFix Contractors",
                "email": "contact@metrofix.com", "phone": "+15551234567",
                "password_hash": hash_password("urbanpulse-contractor"), "active": True,
            })
        authority_users = [
            "urbanpulseai23@gmail.com",
            "maddulajayanth517@gmail.com",
            "lakshmiganeshdarimadugu24@gmail.com",
            "vu.241fa04a61@gmail.com",
            "gajavallirukesh2227@gmail.com",
        ]
        for index, email in enumerate(authority_users, start=1):
            if not authorities.find_one({"email": email}):
                authorities.insert_one({
                    "authority_id": f"AUTH{index:03d}",
                    "authority_name": "UrbanPulse Municipal Authority",
                    "department": "Roads & Engineering", "email": email,
                    "username": email, "password_hash": hash_password("hackathon@123"),
                    "active": True, "created_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc),
                })
        areas = self.collection("pincode_areas")
        area_seed = [
            ("520010", "Benz Circle", "12", "Vijayawada", "NTR", "Andhra Pradesh", "Vijayawada Municipal Corporation"),
            ("520007", "Moghalrajpuram", "7", "Vijayawada", "NTR", "Andhra Pradesh", "Vijayawada Municipal Corporation"),
            ("520008", "Governorpet", "8", "Vijayawada", "NTR", "Andhra Pradesh", "Vijayawada Municipal Corporation"),
            ("520009", "Patamata", "9", "Vijayawada", "NTR", "Andhra Pradesh", "Vijayawada Municipal Corporation"),
            ("520012", "Poranki", "13", "Vijayawada", "NTR", "Andhra Pradesh", "Vijayawada Municipal Corporation"),
            ("530001", "Dwaraka Nagar", "1", "Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", "Greater Visakhapatnam Municipal Corporation"),
            ("530003", "MVP Colony", "3", "Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", "Greater Visakhapatnam Municipal Corporation"),
            ("530016", "Seethammadhara", "16", "Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", "Greater Visakhapatnam Municipal Corporation"),
            ("517501", "Tirupati Central", "1", "Tirupati", "Tirupati", "Andhra Pradesh", "Tirupati Municipal Corporation"),
            ("524003", "Gandhi Nagar", "3", "Nellore", "SPSR Nellore", "Andhra Pradesh", "Nellore Municipal Corporation"),
            ("600001", "Parrys", "1", "Chennai", "Chennai", "Tamil Nadu", "Greater Chennai Corporation"),
            ("600002", "Egmore", "2", "Chennai", "Chennai", "Tamil Nadu", "Greater Chennai Corporation"),
            ("600004", "Mylapore", "4", "Chennai", "Chennai", "Tamil Nadu", "Greater Chennai Corporation"),
            ("600006", "Nungambakkam", "6", "Chennai", "Chennai", "Tamil Nadu", "Greater Chennai Corporation"),
            ("600017", "T Nagar", "17", "Chennai", "Chennai", "Tamil Nadu", "Greater Chennai Corporation"),
            ("600020", "Adyar", "20", "Chennai", "Chennai", "Tamil Nadu", "Greater Chennai Corporation"),
            ("600028", "Raja Annamalaipuram", "28", "Chennai", "Chennai", "Tamil Nadu", "Greater Chennai Corporation"),
            ("600034", "Thousand Lights", "34", "Chennai", "Chennai", "Tamil Nadu", "Greater Chennai Corporation"),
            ("600040", "Anna Nagar", "40", "Chennai", "Chennai", "Tamil Nadu", "Greater Chennai Corporation"),
            ("600083", "Ashok Nagar", "83", "Chennai", "Chennai", "Tamil Nadu", "Greater Chennai Corporation"),
            ("682001", "Fort Kochi", "1", "Kochi", "Ernakulam", "Kerala", "Kochi Municipal Corporation"),
            ("682016", "Kaloor", "16", "Kochi", "Ernakulam", "Kerala", "Kochi Municipal Corporation"),
            ("682017", "Palarivattom", "17", "Kochi", "Ernakulam", "Kerala", "Kochi Municipal Corporation"),
            ("682018", "Vyttila", "18", "Kochi", "Ernakulam", "Kerala", "Kochi Municipal Corporation"),
            ("682020", "Kakkanad", "20", "Kochi", "Ernakulam", "Kerala", "Kochi Municipal Corporation"),
            ("695001", "Thiruvananthapuram Central", "1", "Thiruvananthapuram", "Thiruvananthapuram", "Kerala", "Thiruvananthapuram Corporation"),
            ("695003", "Pattom", "3", "Thiruvananthapuram", "Thiruvananthapuram", "Kerala", "Thiruvananthapuram Corporation"),
            ("673001", "Kozhikode Central", "1", "Kozhikode", "Kozhikode", "Kerala", "Kozhikode Corporation"),
            ("680001", "Thrissur Central", "1", "Thrissur", "Thrissur", "Kerala", "Thrissur Municipal Corporation"),
            ("691001", "Kollam Central", "1", "Kollam", "Kollam", "Kerala", "Kollam Corporation"),
            ("560001", "Bengaluru GPO", "1", "Bengaluru", "Bengaluru Urban", "Karnataka", "BBMP"),
            ("560034", "Koramangala", "34", "Bengaluru", "Bengaluru Urban", "Karnataka", "BBMP"),
            ("560038", "Indiranagar", "38", "Bengaluru", "Bengaluru Urban", "Karnataka", "BBMP"),
            ("560041", "Jayanagar", "41", "Bengaluru", "Bengaluru Urban", "Karnataka", "BBMP"),
            ("560048", "Mahadevapura", "48", "Bengaluru", "Bengaluru Urban", "Karnataka", "BBMP"),
            ("560056", "Nagarbhavi", "56", "Bengaluru", "Bengaluru Urban", "Karnataka", "BBMP"),
            ("560066", "Whitefield", "66", "Bengaluru", "Bengaluru Urban", "Karnataka", "BBMP"),
            ("560076", "Bannerghatta Road", "76", "Bengaluru", "Bengaluru Urban", "Karnataka", "BBMP"),
            ("570001", "Mysuru Central", "1", "Mysuru", "Mysuru", "Karnataka", "Mysuru City Corporation"),
            ("580001", "Hubballi Central", "1", "Hubballi", "Dharwad", "Karnataka", "Hubballi-Dharwad Municipal Corporation"),
            ("452001", "Indore Central", "1", "Indore", "Indore", "Madhya Pradesh", "Indore Municipal Corporation"),
            ("452010", "Vijay Nagar", "10", "Indore", "Indore", "Madhya Pradesh", "Indore Municipal Corporation"),
            ("462001", "Bhopal Central", "1", "Bhopal", "Bhopal", "Madhya Pradesh", "Bhopal Municipal Corporation"),
            ("462016", "Kolar Road", "16", "Bhopal", "Bhopal", "Madhya Pradesh", "Bhopal Municipal Corporation"),
            ("474001", "Gwalior Central", "1", "Gwalior", "Gwalior", "Madhya Pradesh", "Gwalior Municipal Corporation"),
            ("482001", "Jabalpur Central", "1", "Jabalpur", "Jabalpur", "Madhya Pradesh", "Jabalpur Municipal Corporation"),
            ("485001", "Satna Central", "1", "Satna", "Satna", "Madhya Pradesh", "Satna Municipal Corporation"),
            ("456001", "Ujjain Central", "1", "Ujjain", "Ujjain", "Madhya Pradesh", "Ujjain Municipal Corporation"),
            ("452020", "Rau", "20", "Indore", "Indore", "Madhya Pradesh", "Indore Municipal Corporation"),
            ("462023", "Arera Colony", "23", "Bhopal", "Bhopal", "Madhya Pradesh", "Bhopal Municipal Corporation"),
            ("700001", "BBD Bagh", "1", "Kolkata", "Kolkata", "West Bengal", "Kolkata Municipal Corporation"),
            ("700019", "Park Street", "19", "Kolkata", "Kolkata", "West Bengal", "Kolkata Municipal Corporation"),
            ("700029", "Ballygunge", "29", "Kolkata", "Kolkata", "West Bengal", "Kolkata Municipal Corporation"),
            ("700032", "Jadavpur", "32", "Kolkata", "Kolkata", "West Bengal", "Kolkata Municipal Corporation"),
            ("700034", "Behala", "34", "Kolkata", "Kolkata", "West Bengal", "Kolkata Municipal Corporation"),
            ("700040", "Tollygunge", "40", "Kolkata", "Kolkata", "West Bengal", "Kolkata Municipal Corporation"),
            ("700054", "Phoolbagan", "54", "Kolkata", "Kolkata", "West Bengal", "Kolkata Municipal Corporation"),
            ("700075", "Garia", "75", "Kolkata", "Kolkata", "West Bengal", "Kolkata Municipal Corporation"),
            ("700091", "Salt Lake", "91", "Kolkata", "North 24 Parganas", "West Bengal", "Bidhannagar Municipal Corporation"),
            ("713101", "Durgapur Central", "1", "Durgapur", "Paschim Bardhaman", "West Bengal", "Durgapur Municipal Corporation"),
            ("SW1A 1AA", "Westminster", "1", "London", "Greater London", "United Kingdom", "Westminster City Council"),
            ("W1A 1AA", "Marylebone", "1", "London", "Greater London", "United Kingdom", "Westminster City Council"),
            ("M1 1AE", "Manchester Central", "1", "Manchester", "Greater Manchester", "United Kingdom", "Manchester City Council"),
            ("B1 1AA", "Birmingham Central", "1", "Birmingham", "West Midlands", "United Kingdom", "Birmingham City Council"),
            ("L1 1AA", "Liverpool Central", "1", "Liverpool", "Merseyside", "United Kingdom", "Liverpool City Council"),
            ("EH1 1YZ", "Edinburgh Old Town", "1", "Edinburgh", "Midlothian", "United Kingdom", "City of Edinburgh Council"),
            ("G1 1AA", "Glasgow Central", "1", "Glasgow", "Lanarkshire", "United Kingdom", "Glasgow City Council"),
            ("BS1 1AA", "Bristol Central", "1", "Bristol", "Bristol", "United Kingdom", "Bristol City Council"),
            ("CF10 1AA", "Cardiff Central", "1", "Cardiff", "South Glamorgan", "United Kingdom", "Cardiff Council"),
            ("BT1 1AA", "Belfast Central", "1", "Belfast", "County Antrim", "United Kingdom", "Belfast City Council"),
        ]
        for pincode, area, ward_number, city, district, state, authority_name in area_seed:
            if not areas.find_one({"pincode": pincode}):
                areas.insert_one({
                    "pincode": pincode, "area": area, "ward_number": ward_number,
                    "city": city, "district": district, "state": state,
                    "authority_id": "AUTH001", "authority_name": authority_name,
                    "department": "Roads & Engineering", "authority_email": "urbanpulseai23@gmail.com",
                    "active": True,
                })
        complaints = self.collection("complaints")
        if not complaints.find_one({"complaint_id": "CMP-2026-00001"}):
            complaints.insert_one({
                "complaint_id": "CMP-2026-00001", "reporter_phone": "+15557654321",
                "citizen_name": "Demo Citizen", "complaint_type": "Pothole",
                "title": "Large pothole near MG Road", "description": "Demo complaint for dashboard testing.",
                "pincode": "520010", "area": "Benz Circle", "ward_number": "12",
                "city": "Vijayawada", "district": "NTR", "state": "Andhra Pradesh",
                "latitude": 16.4978, "longitude": 80.6498,
                "location_point": {"type": "Point", "coordinates": [80.6498, 16.4978]},
                "severity_level": "HIGH", "estimated_depth_cm": 18.5,
                "authority_id": "AUTH001", "authority_name": "Vijayawada Municipal Corporation",
                "department": "Roads & Engineering", "authority_email": "roads.ward12@example.gov.in",
                "status": "PENDING_VERIFICATION", "email_status": "Demo",
                "duplicate_status": "New", "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc),
            })
        item = complaints.find_one({"complaint_id": "CMP-2026-00001"})
        return {"complaint_id": item["complaint_id"], "status": item["status"], "authority_email": item["authority_email"]}

    def next_complaint_id(self) -> str:
        year = datetime.now(timezone.utc).year
        count = self.collection("complaints").count_documents({}) + 1
        return f"CMP-{year}-{count:05d}"


class _MemoryCollection:
    def __init__(self, records: list[dict[str, Any]]) -> None:
        self.records = records

    def find_one(self, query: dict) -> dict | None:
        return next((record for record in self.records if all(record.get(k) == v for k, v in query.items())), None)

    def insert_one(self, record: dict) -> None:
        self.records.append(dict(record))

    def count_documents(self, query: dict) -> int:
        return sum(1 for record in self.records if all(record.get(k) == v for k, v in query.items()))

    def find(self, query: dict | None = None, sort=None):
        query = query or {}
        records = [record for record in self.records if all(record.get(k) == v for k, v in query.items())]
        if sort:
            for key, direction in reversed(sort):
                records.sort(key=lambda item: item.get(key, ""), reverse=direction < 0)
        return records

    def find_one_and_update(self, query: dict, update: dict, return_document=None):
        record = self.find_one(query)
        if record:
            record.update(update.get("$set", {}))
        return record


store = MongoStore()
