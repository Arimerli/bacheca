import tornado.escape
from bson import ObjectId
from backend.db import messaggi
from backend.handler.persone import BaseHandler
from datetime import datetime

data = datetime.now()
data_bella = data.strftime("%d/%m/%Y %H:%M:%S")

class TasksHandler(BaseHandler):
    async def get(self):
        user = self.get_current_user()
        if not user:
            return self.write_json({"error": "Non autenticato"}, 401)

        cursor = messaggi.find()
        out = []
        async for t in cursor:
            print(str(t["user_id"]), str(user["id"]))
            if str(t["user_id"]) == str(user["id"]):
                out.append({
                    "id": str(t["_id"]),
                    "text": t["text"],
                    "dataeora": t["dataeora"],
                    "deletable": "True"
                })

            else:
                out.append({
                    "id": str(t["_id"]),
                    "text": t["text"],
                    "dataeora": t["dataeora"],
                    "deletable": "False"
                })

        return self.write_json({"items": out})

    async def post(self):

        user = self.get_current_user()
        if not user:
            return self.write_json({"error": "Non autenticato"}, 401)

        body = tornado.escape.json_decode(self.request.body)
        text = body.get("text", "").strip()
        text = str(text) + " -- autore: " + str(user["email"])


        if not text:
            return self.write_json({"error": "Testo obbligatorio"}, 400)

        result = await messaggi.insert_one({
            "user_id": ObjectId(user["id"]),
            "text": text,
            "dataeora": data_bella
        })

        return self.write_json({"id": str(result.inserted_id)}, 201)

class TaskDeleteHandler(BaseHandler):
    async def delete(self, task_id):
        user = self.get_current_user()
        if not user:
            return self.write_json({"error": "Non autenticato"}, 401)

        await messaggi.delete_one({
            "_id": ObjectId(task_id),
            "user_id": ObjectId(user["id"])
        })

        return self.write_json({"message": "Eliminato"})




