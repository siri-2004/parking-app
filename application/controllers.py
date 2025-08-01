from flask import Flask, render_template, redirect, request, session, url_for, flash
from flask import current_app as app 
#from .models import User, Parking_lot, Parking_spot
from .models import *
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")


@app.route("/login", methods=["GET","POST"] )
def login():
    if request.method == "POST":
        username = request.form.get("username")
        pwd = request.form.get("pwd")
        this_user = User.query.filter_by(username=username).first()
        if this_user and this_user.password == pwd:
            if this_user.type == "admin":
                return redirect("/admin")
            else:
                session['user']= this_user.to_dict()
                return redirect(url_for('user_dash'))
        else:
            return render_template("error.html")
    return render_template("login.html")


@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        pwd = request.form.get("pwd")
        user_name = User.query.filter_by(username=username).first()
        user_email = User.query.filter_by(email=email).first()
        if user_name or user_email:
            return "Username or email already exists"
        else:
            user = User(username=username, email=email, password=pwd)
            db.session.add(user)
            db.session.commit()
        return redirect("/login")
    return render_template("register.html")    


@app.route('/admin', methods=["GET", "POST"])
def admin():
    username = request.args.get("user")
    this_user = User.query.filter_by(username=username).first()
    if request.method == "POST":
        primary_loc = request.form.get("primary_loc")
        price = request.form.get("price")
        address = request.form.get("address")
        pincode = request.form.get("pincode")
        max_spots = int(request.form.get("max_spots"))
        new_lot = Parking_lot(primary_loc=primary_loc,price=price,address=address,pincode=pincode,max_spots=max_spots)
        db.session.add(new_lot)
        db.session.commit()
        for i in range(max_spots):
            slot = Parking_spot(lot_id=new_lot.id,status='available')
            db.session.add(slot)
        db.session.commit()
        return redirect("/admin")
    all_lots = Parking_lot.query.all()
    lot_data = []
    for lot in all_lots:
        total = Parking_spot.query.filter_by(lot_id=lot.id).count()
        occupied = Parking_spot.query.filter_by(lot_id=lot.id, status='occupied').count()
        editable = (occupied == 0)
        lot_data.append({'id': lot.id,'primary_loc': lot.primary_loc,'address': lot.address,'pincode': lot.pincode,'price': lot.price,'total': total,'occupied': occupied,'editable': editable})
    return render_template("admin_dash.html", this_user=this_user, lots=lot_data)


@app.route("/dashboard")
def user_dash():
    this_user = session['user']
    user_id = this_user['id']
    occupied_spots = Parking_spot.query.filter_by(user_id=user_id, status='occupied').all()
    all_lots = Parking_lot.query.all()
    available_lots = []
    for lot in all_lots:
        available_count = Parking_spot.query.filter_by(lot_id=lot.id, status='available').count()
        occupied_count = Parking_spot.query.filter_by(lot_id=lot.id, status='occupied', user_id=user_id).count()
        if available_count > 0:
            available_lots.append({'id': lot.id,'primary_loc': lot.primary_loc,'pincode': lot.pincode,'available': available_count,'occupied': occupied_count,'total': lot.max_spots})
    return render_template("user_dash.html", this_user=this_user, occupied_spots=occupied_spots, available_lots=available_lots)


@app.route('/create/parking_lot', methods=["GET","POST"])
def create_parking_lot():
    this_user= User.query.filter_by(type="admin").first()
    if request.method == "POST":
        primary_loc = request.form.get("primary_loc")
        price = request.form.get("price")
        address = request.form.get("address")
        pincode = request.form.get("pincode")
        max_spots = int(request.form.get("max_spots"))
        lot = Parking_lot(primary_loc=primary_loc, price=price, address=address, pincode=pincode, max_spots=max_spots)
        db.session.add(lot)
        db.session.commit()
        for i in range(1, max_spots + 1):
            spot = Parking_spot(lot_id=lot.id, status='available')
            db.session.add(spot)
            db.session.commit()
        return redirect("/admin")
    return render_template("create_lot.html")


@app.route("/edit_lot/<int:lot_id>", methods=["GET", "POST"])
def edit_lot(lot_id):
    lot = Parking_lot.query.get_or_404(lot_id)
    occupied_spots = Parking_spot.query.filter_by(lot_id=lot.id, status='occupied').count()
    if occupied_spots > 0:
        flash("Cannot edit lot while any parking spot is occupied.", "danger")
        return redirect("/admin")
    if request.method == "POST":
        lot.primary_loc = request.form.get("primary_loc")
        lot.price = request.form.get("price")
        lot.address = request.form.get("address")
        lot.pincode = request.form.get("pincode")
        new_max_spots = int(request.form.get("max_spots"))
        Parking_spot.query.filter_by(lot_id=lot.id).delete()
        db.session.commit()
        lot.max_spots = new_max_spots
        db.session.commit()
        for i in range(new_max_spots):
            new_spot = Parking_spot(lot_id=lot.id, status='available')
            db.session.add(new_spot)
        db.session.commit()
        flash("Lot updated successfully!", "success")
        return redirect("/admin")
    return render_template("edit_lot.html", lot=lot)


@app.route("/delete_lot/<int:lot_id>", methods=["POST"])
def delete_lot(lot_id):
    lot = Parking_lot.query.get(lot_id)
    occupied = Parking_spot.query.filter_by(lot_id=lot_id, status="occupied").first()
    if occupied:
        return "Cannot delete. Some spots are occupied."
    Parking_spot.query.filter_by(lot_id=lot_id).delete()
    db.session.delete(lot)
    db.session.commit()
    return redirect("/admin")


@app.route("/occupy_spot/<int:lot_id>")
def occupy_spot(lot_id):
    this_user = session.get('user')
    if not this_user:
        return redirect('/login')
    user_id = this_user['id']
    available_spot = Parking_spot.query.filter_by(lot_id=lot_id, status='available').first()
    if not available_spot:
        flash("No available spots in this lot.", "danger")
        return redirect("/dashboard")
    available_spot.status = 'occupied'
    available_spot.user_id = user_id
    available_spot.occupied_at = datetime.now()

    history = Parking_history(
        user_id=user_id,
        lot_id=lot_id,
        spot_id=available_spot.id,
        action='occupied',
        timestamp=datetime.now()
    )
    db.session.add(history)
    db.session.commit()

    return redirect("/dashboard")


@app.route("/release_spot/<int:spot_id>")
def release_spot(spot_id):
    spot = Parking_spot.query.get_or_404(spot_id)
    if spot.status == 'occupied':
        previous_user_id = spot.user_id
        spot.status = 'available'
        spot.user_id = None
        spot.released_at = datetime.now()
        history = Parking_history(
            user_id=previous_user_id,
            lot_id=spot.lot_id,
            spot_id=spot.id,
            action='released',
            timestamp=datetime.now()
        )
        db.session.add(history)
        db.session.commit()
    return redirect("/dashboard")


@app.route("/admin/summary")
def admin_summary():
    total_lots = Parking_lot.query.count()
    total_users = User.query.filter_by(type='general').count()
    occupied = Parking_spot.query.filter_by(status='occupied').count()
    available = Parking_spot.query.filter_by(status='available').count()
    labels = ['Occupied', 'Available']
    sizes = [occupied, available]
    colors = ['red', 'green']
    plt.pie(sizes, labels=labels, colors=colors, autopct="%1.1f%%")
    plt.title("Spot Occupancy")
    plt.savefig("static/pie.png")
    plt.clf()
    plt.bar(labels, sizes, color=colors)
    plt.xlabel("Status")
    plt.ylabel("No. of Spots")
    plt.title("Occupied vs Available Spots")
    plt.savefig("static/bar.png")
    plt.clf()
    return render_template("admin_summary.html", total_lots=total_lots, total_users=total_users, occupied=occupied, available=available)

@app.route("/user/history")
def user_history():
    if 'user' not in session:
        return redirect("/login")
    user_id = session['user']['id']
    history = Parking_history.query.filter_by(user_id=user_id).order_by(Parking_history.timestamp.desc()).all()
    return render_template("user_history.html", this_user=session['user'], history=[h.to_dict() for h in history])



@app.route('/user/summary')
def user_summary():
    occupied = Parking_history.query.filter_by(action='occupied').count()
    released = Parking_history.query.filter_by(action='released').count()
    labels = ['Occupied', 'Released']
    sizes = [occupied, released]
    colors = ['red', 'green']
    plt.pie(sizes, labels=labels, colors=colors, autopct="%1.1f%%")
    plt.title("Pie")
    plt.savefig("static/user_pie.png")
    plt.clf()
    plt.bar(labels, sizes, color=colors)
    plt.xlabel("No. of times")
    plt.ylabel("Action")
    plt.title("Bar")
    plt.savefig("static/user_bar.png")
    plt.clf()
    return render_template("user_summary.html", occupied = occupied, released = released)

@app.route("/admin/user_details")
def admin_user_details():
    users = User.query.filter_by(type='general').all()
    summary = []
    for user in users:
        for spot in user.parking_spots:
            if spot.status == "occupied" or spot.released_at is not None:
                summary.append({
                    "username": user.username,
                    "lot": spot.parking_lot.primary_loc,
                    "spot_id": spot.id,
                    "occupied_at": spot.occupied_at.strftime("%Y-%m-%d %H:%M") if spot.occupied_at else "-",
                    "released_at": spot.released_at.strftime("%Y-%m-%d %H:%M") if spot.released_at else "-"
                })
    return render_template("admin_user_details.html", summary=summary)

