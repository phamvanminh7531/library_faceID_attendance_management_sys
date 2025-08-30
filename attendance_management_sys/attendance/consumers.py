import json
from channels.generic.websocket import AsyncWebsocketConsumer

class AttendanceConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("attendance_group", self.channel_name)
        await self.accept()
        print("Client connected!")

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("attendance_group", self.channel_name)
        print("Client disconnected!")

    async def attendance_event(self, event):
        """
        Nhận signal từ post_save (AttendanceRecord)
        """
        print("Full event received:", event)

        # Chỉ lấy data gửi đi
        data = event.get("data", {})

        try:
            await self.send(text_data=json.dumps({
                "student_code": data.get("student_code"),
                "checkin_time": data.get("checkin_time"),
                "checkout_time": data.get("checkout_time"),
                "duration_minutes": data.get("duration_minutes"),
                "event": data.get("event"),
                "test": data.get("test"),
            }))
            print("Data sent to client successfully:", data)
        except Exception as e:
            print(f"Error sending data to client: {e}")

    async def receive(self, text_data):
        print("Received message from client:", text_data)

