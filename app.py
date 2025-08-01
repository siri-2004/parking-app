from flask import Flask
from application.database import db 
# from application.models import *
app = None

def create_app():
  app= Flask(__name__)
  app.debug = True
  app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///vpa.sqlite3"
  app.config['SECRET_KEY'] = 'secret'
  db.init_app(app) 
  app.app_context().push()
  return app

app = create_app()
from application.controllers import *

if __name__ == '__main__':
  # db.create_all()
  # user1 = User(username="admin123",email="admin@user.com",password="1234",type="admin")
  # db.session.add(user1)
  # db.session.commit()
  app.run()