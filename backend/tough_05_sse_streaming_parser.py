import json
from typing import List, Dict, Any, Generator

class SSEEventStreamParser:
    """Production SSE Chunk Buffer & Event Stream Protocol Parser."""
    
    def __init__(self):
        self.buffer = ""

    def feed_chunk(self, chunk: str) -> List[Dict[str, Any]]:
        self.buffer += chunk
        events = []
        
        while "\n\n" in self.buffer:
            raw_event, self.buffer = self.buffer.split("\n\n", 1)
            lines = raw_event.strip().split("\n")
            event_type = "message"
            data_str = ""
            
            for line in lines:
                if line.startswith("event:"):
                    event_type = line[6:].strip()
                elif line.startswith("data:"):
                    data_str += line[5:].strip()
                    
            if data_str:
                try:
                    payload = json.loads(data_str)
                except Exception:
                    payload = {"text": data_str}
                events.append({"event": event_type, "data": payload})
                
        return events
