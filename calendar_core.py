from datetime import datetime, timedelta
from typing import List, Dict, Optional
import json
import uuid


class Event:
    def __init__(self, title: str, start_time: datetime, end_time: datetime, 
                 description: str = "", event_id: str = None):
        self.id = event_id or str(uuid.uuid4())
        self.title = title
        self.start_time = start_time
        self.end_time = end_time
        self.description = description
    
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "description": self.description
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            title=data["title"],
            start_time=datetime.fromisoformat(data["start_time"]),
            end_time=datetime.fromisoformat(data["end_time"]),
            description=data.get("description", ""),
            event_id=data["id"]
        )


class Calendar:
    def __init__(self, storage_file: str = "calendar_events.json"):
        self.storage_file = storage_file
        self.events: List[Event] = []
        self.load_events()
    
    def save_events(self):
        with open(self.storage_file, 'w') as f:
            json.dump([event.to_dict() for event in self.events], f, indent=2)
    
    def load_events(self):
        try:
            with open(self.storage_file, 'r') as f:
                content = f.read().strip()
                if not content:
                    self.events = []
                else:
                    data = json.loads(content)
                    self.events = [Event.from_dict(event_data) for event_data in data]
        except (FileNotFoundError, json.JSONDecodeError):
            self.events = []
            # Create empty file
            self.save_events()
    
    def create_event(self, title: str, start_time: datetime, end_time: datetime, 
                    description: str = "") -> str:
        if start_time >= end_time:
            raise ValueError("Start time must be before end time")
        
        event = Event(title, start_time, end_time, description)
        self.events.append(event)
        self.save_events()
        return event.id
    
    def get_events(self, start_date: Optional[datetime] = None, 
                   end_date: Optional[datetime] = None) -> List[Dict]:
        filtered_events = self.events
        
        if start_date:
            filtered_events = [e for e in filtered_events if e.end_time >= start_date]
        if end_date:
            filtered_events = [e for e in filtered_events if e.start_time <= end_date]
        
        return [event.to_dict() for event in sorted(filtered_events, key=lambda x: x.start_time)]
    
    def update_event(self, event_id: str, title: str = None, start_time: datetime = None,
                    end_time: datetime = None, description: str = None) -> bool:
        for event in self.events:
            if event.id == event_id:
                if title is not None:
                    event.title = title
                if start_time is not None:
                    event.start_time = start_time
                if end_time is not None:
                    event.end_time = end_time
                if description is not None:
                    event.description = description
                
                if event.start_time >= event.end_time:
                    raise ValueError("Start time must be before end time")
                
                self.save_events()
                return True
        return False
    
    def delete_event(self, event_id: str) -> bool:
        for i, event in enumerate(self.events):
            if event.id == event_id:
                del self.events[i]
                self.save_events()
                return True
        return False
    
    def find_free_time(self, duration_minutes: int, start_date: datetime, 
                      end_date: datetime, working_hours: tuple = (9, 17)) -> List[Dict]:
        duration = timedelta(minutes=duration_minutes)
        free_slots = []
        
        current_time = start_date.replace(hour=working_hours[0], minute=0, second=0, microsecond=0)
        
        while current_time.date() <= end_date.date():
            day_end = current_time.replace(hour=working_hours[1], minute=0, second=0, microsecond=0)
            
            day_events = [e for e in self.events 
                         if e.start_time.date() == current_time.date() and 
                         e.start_time < day_end and e.end_time > current_time]
            day_events.sort(key=lambda x: x.start_time)
            
            slot_start = current_time
            for event in day_events:
                if event.start_time > slot_start and (event.start_time - slot_start) >= duration:
                    free_slots.append({
                        "start_time": slot_start.isoformat(),
                        "end_time": event.start_time.isoformat(),
                        "duration_minutes": int((event.start_time - slot_start).total_seconds() / 60)
                    })
                slot_start = max(slot_start, event.end_time)
            
            if day_end > slot_start and (day_end - slot_start) >= duration:
                free_slots.append({
                    "start_time": slot_start.isoformat(),
                    "end_time": day_end.isoformat(),
                    "duration_minutes": int((day_end - slot_start).total_seconds() / 60)
                })
            
            current_time = (current_time + timedelta(days=1)).replace(hour=working_hours[0], minute=0)
        
        return free_slots
    
    def schedule_meeting(self, title: str, duration_minutes: int, participants: List[str],
                        preferred_start: datetime, preferred_end: datetime) -> Optional[str]:
        free_slots = self.find_free_time(duration_minutes, preferred_start, preferred_end)
        
        if not free_slots:
            return None
        
        best_slot = free_slots[0]
        meeting_start = datetime.fromisoformat(best_slot["start_time"])
        meeting_end = meeting_start + timedelta(minutes=duration_minutes)
        
        description = f"Participants: {', '.join(participants)}"
        return self.create_event(title, meeting_start, meeting_end, description)