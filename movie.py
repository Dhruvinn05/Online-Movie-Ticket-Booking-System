import re
from datetime import datetime
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import qrcode
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

# Simulated databases
users = {}  # Stores user data: {email: {name, password, phone, wallet_balance}}
admins = {"bhimani@gmail.com": {"password": "bhimani2620", "name": "Dhruvin"}}
movies = {}  # Stores movie data: {movie_id: {title, duration, genre, language}}
shows = {}  # Stores show data: {show_id: {movie_id, date, time, screen, price, city, seats}}
screens = {1: "Rajhans Cinemas", 2: "PVR Acropolis", 3: "Orange Cinema"}  # Theater Screens
bookings = {}  # {booking_id: {user_email, show_id, seats, total, status, payment_method, coupon_used, discount, invoice}}
coupons = {
    "WELCOME10": {"type": "percentage", "value": 10, "valid": True},
    "FLAT50": {"type": "fixed", "value": 50, "valid": True},
    "WEEKEND25": {"type": "percentage", "value": 25, "valid": True},
    "FAMILYFUN40": {"type": "percentage", "value": 40, "valid": True},
    "PREMIUMSEATS75": {"type": "fixed", "value": 75, "valid": True}
}

# File to store movies and shows
MOVIE_FILE = "movie.txt"

# Load movies and shows from file
def load_movies_and_shows():
    if not os.path.exists(MOVIE_FILE):
        return
    
    with open(MOVIE_FILE, 'r') as file:
        lines = file.readlines()
        for line in lines:
            if line.startswith("Movie:"):
                parts = line.strip().split(',')
                movie_id = int(parts[0].split(':')[1].strip())
                title = parts[1].strip()
                duration = parts[2].strip()
                genre = parts[3].strip()
                language = parts[4].strip()
                movies[movie_id] = {"title": title, "duration": duration, "genre": genre, "language": language}
            elif line.startswith("Show:"):
                parts = line.strip().split(',')
                show_id = int(parts[0].split(':')[1].strip())
                movie_id = int(parts[1].strip())
                date = parts[2].strip()
                time = parts[3].strip()
                screen = int(parts[4].strip())
                city = parts[5].strip()
                price = float(parts[6].strip())
                seats = {f"{row}{seat:02}": "available" for row in 'ABCDEFGHIJ' for seat in range(1, 16)}
                shows[show_id] = {
                    "movie_id": movie_id,
                    "date": date,
                    "time": time,
                    "screen": screen,
                    "price": price,
                    "city": city,
                    "seats": seats
                }

# Save movies and shows to file
def save_movies_and_shows():
    with open(MOVIE_FILE, 'w') as file:
        for movie_id, movie in movies.items():
            file.write(f"Movie:{movie_id},{movie['title']},{movie['duration']},{movie['genre']},{movie['language']}\n")
        for show_id, show in shows.items():
            file.write(f"Show:{show_id},{show['movie_id']},{show['date']},{show['time']},{show['screen']},{show['city']},{show['price']}\n")

# Validators
def is_valid_password(password):
    return bool(re.match(r'^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$', password))

def is_valid_phone(phone):
    return bool(re.match(r'^\d{10}$', phone))

def is_valid_card(number):
    return bool(re.match(r'^\d{16}$', number))

def is_valid_cvv(cvv):
    return bool(re.match(r'^\d{3}$', cvv))

def is_valid_upi(upi):
    return bool(re.match(r'^[\w.-]+@[\w]+$', upi))

# Payment functions
def apply_coupon(total):
    print("\nAvailable Coupons:")
    for code, details in coupons.items():
        if details["valid"]:
            print(f"{code}: {details['value']}{'%' if details['type'] == 'percentage' else '₹'} off")
    
    code = input("Enter coupon code (or skip): ").strip().upper()
    if not code:
        return total, None
    
    coupon = coupons.get(code)
    if not coupon or not coupon["valid"]:
        print("Invalid or expired coupon!")
        return total, None
    
    if coupon["type"] == "percentage":
        discount = total * coupon["value"] / 100
    else:
        discount = min(coupon["value"], total)
    
    new_total = total - discount
    print(f"Applied {code}: ₹{discount:.2f} discount")
    return new_total, code

def generate_pdf(invoice_text, filename):
    try:
        c = canvas.Canvas(filename, pagesize=letter)
        width, height = letter
        text = c.beginText(40, height - 40)
        text.setFont("Helvetica", 12)
        for line in invoice_text.split('\n'):
            text.textLine(line.strip())
        c.drawText(text)
        c.save()
        return True
    except Exception as e:
        print(f"Error generating PDF: {e}")
        return False

# New QR Code Generation Function
def generate_qr_code(data, filename):
    try:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(filename)
        return True
    except Exception as e:
        print(f"Error generating QR code: {e}")
        return False

# Enhanced Email Function
def send_email(to_email, subject, body, attachments=None):
    try:
        msg = MIMEMultipart()
        msg['From'] = "cinema@example.com"
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        if attachments:
            for file in attachments:
                with open(file, "rb") as f:
                    part = MIMEApplication(f.read(), Name=os.path.basename(file))
                    part['Content-Disposition'] = f'attachment; filename="{os.path.basename(file)}"'
                    msg.attach(part)

        # Simulated email send
        print(f"\nEmail sent to {to_email} with subject: {subject}")
        print(f"Body content: {body[:50]}...")
        if attachments:
            print(f"Attachments: {', '.join(attachments)}")
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

# New SMS Function
def send_sms(phone, message):
    try:
        print(f"\nSMS sent to {phone}:")
        print(f"Message: {message[:50]}...")
        return True
    except Exception as e:
        print(f"Error sending SMS: {e}")
        return False

def generate_invoice(booking_id, booking_data):
    show = shows[booking_data["show_id"]]
    movie = movies[show["movie_id"]]
    user = users[booking_data["user_email"]]
    
    invoice = f"""
    ==============================
          CINEMA INVOICE
    ==============================
    Booking ID: {booking_id}
    Date: {datetime.now().strftime("%Y-%m-%d %H:%M")}
    
    Customer: {user['name']}
    Email: {booking_data['user_email']}
    Phone: {user['phone']}
    
    Movie: {movie['title']}
    Duration: {movie['duration']} mins
    Show Date: {show['date']}
    Show Time: {show['time']}
    Screen: {screens[show['screen']]}
    City: {show['city']}
    
    Seats: {', '.join(booking_data['seats'])}
    Total Seats: {len(booking_data['seats'])}
    Price per Ticket: ₹{show['price']:.2f}
    ----------------------------------
    Subtotal: ₹{booking_data['total'] + booking_data.get('discount', 0):.2f}
    Discount: ₹{booking_data.get('discount', 0):.2f}
    Total: ₹{booking_data['total']:.2f}
    
    Payment Method: {booking_data['payment_method']['type']}
    {"Card ending with: " + booking_data['payment_method']['card'][-4:] 
        if booking_data['payment_method']['type'] == 'card' else ''}
    {"UPI ID: " + booking_data['payment_method']['upi'] 
        if booking_data['payment_method']['type'] == 'upi' else ''}
    {"Wallet: " + booking_data['payment_method']['phone'] 
        if booking_data['payment_method']['type'] == 'wallet' else ''}
    
    Status: {booking_data['status']}
    Coupon Used: {booking_data.get('coupon_used', 'None')}
    ==============================
     Thank You for Choosing Us!
    ==============================
    """
    pdf_filename = f"booking_{booking_id}.pdf"
    if generate_pdf(invoice, pdf_filename):
        print(f"PDF ticket generated: {pdf_filename}")

    qr_filename = f"booking_{booking_id}_qrcode.png"
    qr_data = f"""Booking ID: {booking_id}
Show ID: {booking_data['show_id']}
Movie: {movie['title']}
Seats: {', '.join(booking_data['seats'])}
Total: ₹{booking_data['total']:.2f}"""
    if generate_qr_code(qr_data, qr_filename):
        print(f"QR Code generated: {qr_filename}")

    # Send notifications
    email_body = f"""Dear {user['name']},
Your booking for {movie['title']} is confirmed.
{invoice}"""
    send_email(
        booking_data['user_email'],
        f"Booking Confirmation - {booking_id}",
        email_body,
        [pdf_filename, qr_filename]
    )

    sms_message = f"""Hi {user['name']}, your booking {booking_id} for {movie['title']} 
is confirmed. {len(booking_data['seats'])} seats booked."""
    send_sms(user['phone'], sms_message)
    return invoice

def authenticate_admin(admin):
    if admin is None:
        print("Unauthorized access! Admin login required.")
        return False
    return True

# User Registration
def register_user():
    print("\n=== User Registration ===")
    name = input("Enter Username: ").strip()
    email = input("Email: ").lower().strip()
    
    if email in users:
        print("Error: Email already registered!")
        return
    
    while True:
        password = input("Password (Min 8 chars, 1 letter, 1 number, 1 symbol): ").strip()
        if is_valid_password(password):
            break
        print("Invalid password! Must be at least 8 characters long and include a letter, number, and symbol.")
    
    while True:
        phone = input("Phone Number: ").strip()
        if is_valid_phone(phone):
            break
        print("Error: Your phone number is not valid! Must be exactly 10 digits.")
    
    users[email] = {"name": name, "password": password, "phone": phone, "wallet_balance": 10000.0}
    print(f"Success: {name} registered successfully!")

# User Login
def user_login():
    print("\n=== User Login ===")
    email = input("Email: ").lower().strip()
    password = input("Password: ").strip()
    
    if email not in users or users[email]["password"] != password:
        print("Error: Invalid email or password!")
        return None
    
    print(f"Welcome back, {users[email]['name']}!")
    return {"email": email, **users[email]}  # Include email in the user dictionary

# Admin Login
def admin_login():
    print("\n=== Admin Login ===")
    email = input("Admin Email: ").lower().strip()
    password = input("Password: ").strip()
    
    if email not in admins or admins[email]["password"] != password:
        print("Error: Invalid admin credentials!")
        return None
    
    print(f"Admin Access Granted: {admins[email]['name']}")
    return admins[email]

# Admin Features
def add_movie(admin):
    if not authenticate_admin(admin):
        return
    title = input("Enter movie title: ").strip()
    duration = input("Enter movie duration (in minutes): ").strip()
    genre = input("Enter movie genre: ").strip()
    language = input("Enter movie language: ").strip()
    movie_id = len(movies) + 1
    movies[movie_id] = {"title": title, "duration": duration, "genre": genre, "language": language}
    save_movies_and_shows()
    print(f"Movie '{title}' added successfully!")

def remove_movie(admin):
    if not authenticate_admin(admin):
        return
    if not movies:
        print("No movies available to remove.")
        return
    print("Available Movies:", movies)
    movie_id = int(input("Enter movie ID to remove: "))
    if movie_id in movies:
        del movies[movie_id]
        save_movies_and_shows()
        print("Movie removed successfully!")
    else:
        print("Movie not found!")

def add_show(admin):
    if not authenticate_admin(admin):
        return
    
    if not movies:
        print("No movies available to schedule a show.")
        return
    
    print("Available Movies:", movies)
    movie_id = int(input("Enter movie ID: "))
    
    if movie_id not in movies:
        print("Invalid movie ID!")
        return
    
    # Date Validation
    while True:
        date = input("Enter show date (YYYY-MM-DD): ").strip()
        try:
            show_date = datetime.strptime(date, "%Y-%m-%d").date()
            current_date = datetime.now().date()
            
            if show_date < current_date:
                print("Error: Date must be today or in the future!")
            else:
                break
        except ValueError:
            print("Invalid date format! Please use YYYY-MM-DD.")
    
    # Time Validation
    while True:
        time = input("Enter show time (HH:MM): ").strip()
        try:
            show_time = datetime.strptime(time, "%H:%M").time()
            current_time = datetime.now().time()
            
            if show_date == current_date and show_time <= current_time:
                print("Error: Time must be in the future for today's date!")
            else:
                break
        except ValueError:
            print("Invalid time format! Please use HH:MM.")
    
    print("Available Screens:", screens)
    screen = int(input("Enter screen number: "))
    city = input("Enter city: ").strip()
    price = float(input("Enter ticket price: "))
    
    show_id = len(shows) + 1
    shows[show_id] = {
        "movie_id": movie_id,
        "date": date,
        "time": time,
        "screen": screen,
        "price": price,
        "city": city,
        "seats": {f"{row}{seat:02}": "available" for row in 'ABCDEFGHIJ' for seat in range(1, 16)}
    }
    
    save_movies_and_shows()
    print(f"Show added successfully for '{movies[movie_id]['title']}' in {city}!")

def update_show(admin):
    if not authenticate_admin(admin):
        return
    if not shows:
        print("No shows available to update.")
        return
    print("Available Shows:", shows)
    show_id = int(input("Enter show ID to update: "))
    if show_id in shows:
        date = input("Enter new show date (YYYY-MM-DD): ")
        time = input("Enter new show time (HH:MM): ")
        price = float(input("Enter new ticket price: "))
        shows[show_id].update({"date": date, "time": time, "price": price})
        save_movies_and_shows()
        print("Show updated successfully!")
    else:
        print("Show not found!")

def cancel_show(admin):
    if not authenticate_admin(admin):
        return
    if not shows:
        print("No shows available to cancel.")
        return
    print("Available Shows:", shows)
    show_id = int(input("Enter show ID to cancel: "))
    if show_id in shows:
        # Refund all users who booked tickets for this show
        for booking_id, booking in bookings.items():
            if booking["show_id"] == show_id and booking["status"] == "confirmed":
                user_email = booking["user_email"]
                users[user_email]["wallet_balance"] += booking["total"]
                booking["status"] = "refunded"
                print(f"Refunded ₹{booking['total']:.2f} to {user_email}")
        
        del shows[show_id]
        save_movies_and_shows()
        print("Show canceled successfully!")
    else:
        print("Show not found!")

# New Admin Features
def view_total_bookings_revenue(admin):
    if not authenticate_admin(admin):
        return
    
    total_bookings = len(bookings)
    total_revenue = sum(booking['total'] for booking in bookings.values())
    
    print("\n=== Total Bookings and Revenue ===")
    print(f"Total Bookings: {total_bookings}")
    print(f"Total Revenue: ₹{total_revenue:.2f}")

def manage_users_bookings(admin):
    if not authenticate_admin(admin):
        return
    
    print("\n=== Manage Users and Bookings ===")
    print("1. View All Users")
    print("2. View All Bookings")
    print("3. Cancel a Booking")
    print("4. Return to Main Menu")
    
    choice = input("Select option: ").strip()
    
    if choice == "1":
        print("\nAll Users:")
        for email, user in users.items():
            print(f"Email: {email}, Name: {user['name']}, Phone: {user['phone']}, Wallet Balance: ₹{user['wallet_balance']:.2f}")
    elif choice == "2":
        print("\nAll Bookings:")
        for booking_id, booking in bookings.items():
            show = shows[booking['show_id']]
            movie = movies[show['movie_id']]
            print(f"Booking ID: {booking_id}, Movie: {movie['title']}, User: {booking['user_email']}, Seats: {', '.join(booking['seats'])}, Total: ₹{booking['total']:.2f}, Status: {booking['status']}")
    elif choice == "3":
        booking_id = int(input("Enter booking ID to cancel: "))
        if booking_id in bookings:
            booking = bookings[booking_id]
            if booking["status"] == "confirmed":
                users[booking['user_email']]['wallet_balance'] += booking["total"]
                booking["status"] = "canceled"
                print(f"Booking {booking_id} canceled. Refunded ₹{booking['total']:.2f} to user's wallet.")
            else:
                print("Booking is already canceled or refunded.")
        else:
            print("Invalid booking ID!")
    elif choice == "4":
        return
    else:
        print("Invalid choice!")

def track_seat_availability(admin):
    if not authenticate_admin(admin):
        return
    
    print("\n=== Track Seat Availability ===")
    for show_id, show in shows.items():
        movie = movies[show['movie_id']]
        available_seats = sum(1 for seat in show['seats'].values() if seat == "available")
        total_seats = len(show['seats'])
        print(f"Show ID: {show_id}, Movie: {movie['title']}, Available Seats: {available_seats}/{total_seats}")

# User Features
def view_movies_and_shows(user):
    if user is None:
        print("Error: User must be logged in!")
        return
    print("\n=== Movies and Shows ===")
    if not movies:
        print("No movies available.")
        return
    for movie_id, movie in movies.items():
        print(f"\nMovie ID: {movie_id}")
        print(f"Title: {movie['title']}")
        print(f"Genre: {movie['genre']}")
        print(f"Language: {movie['language']}")
        print(f"Duration: {movie['duration']} minutes")
        found = False
        for show_id, show in shows.items():
            if show['movie_id'] == movie_id:
                found = True
                screen = screens.get(show['screen'], "Unknown Screen")
                print(f"  Show ID: {show_id}")
                print(f"  Date: {show['date']}, Time: {show['time']}")
                print(f"  Screen: {screen}, City: {show['city']}")
                print(f"  Price: {show['price']}")
        if not found:
            print("  No shows scheduled.")

def search_movies(user):
    if user is None:
        print("Error: User must be logged in!")
        return
    print("\n=== Search Movies ===")
    keyword = input("Enter search keyword (name, genre, language): ").strip().lower()
    found = False
    for movie_id, movie in movies.items():
        if (keyword in movie['title'].lower() or
            keyword in movie['genre'].lower() or
            keyword in movie['language'].lower()):
            found = True
            print(f"\nMovie ID: {movie_id}")
            print(f"Title: {movie['title']}")
            print(f"Genre: {movie['genre']}")
            print(f"Language: {movie['language']}")
            print(f"Duration: {movie['duration']} mins")
            show_exists = any(show['movie_id'] == movie_id for show in shows.values())
            print("  Shows available: " + ("Yes" if show_exists else "No"))
    if not found:
        print("No movies found matching the keyword.")

def filter_movies(user):
    if user is None:
        print("Error: User must be logged in!")
        return
    print("\n=== Filter Movies ===")
    city = input("Enter city to filter (leave empty to skip): ").strip()
    date = input("Enter date (YYYY-MM-DD) to filter (leave empty to skip): ").strip()
    min_price = input("Enter minimum price (leave empty to skip): ").strip()
    max_price = input("Enter maximum price (leave empty to skip): ").strip()
    
    try:
        min_price = float(min_price) if min_price else None
        max_price = float(max_price) if max_price else None
    except ValueError:
        print("Invalid price input. Please enter numeric values.")
        return
    
    filtered_shows = []
    for show_id, show in shows.items():
        if city and show['city'].lower() != city.lower():
            continue
        if date and show['date'] != date:
            continue
        price = show['price']
        if min_price is not None and price < min_price:
            continue
        if max_price is not None and price > max_price:
            continue
        filtered_shows.append((show_id, show))
    
    if not filtered_shows:
        print("No shows found matching the criteria.")
        return
    
    print("\nMatching Shows:")
    for show_id, show in filtered_shows:
        movie = movies.get(show['movie_id'])
        if not movie:
            continue
        screen = screens.get(show['screen'], "Unknown Screen")
        print(f"\nShow ID: {show_id}")
        print(f"Movie: {movie['title']} ({movie['genre']}, {movie['language']})")
        print(f"Date: {show['date']}, Time: {show['time']}")
        print(f"Screen: {screen}, City: {show['city']}")
        print(f"Price: {show['price']}")

# Seat Management Functions
def generate_seats():
    return {f"{row}{seat:02}": "available" for row in 'ABCDEFGHIJ' for seat in range(1, 16)}

def display_seat_matrix(seats):
    print("\n" + " "*5 + "SCREEN HERE")
    print("     " + "-"*45)
    print("      " + " ".join(f"{i:2}" for i in range(1, 16)))
    for row in 'ABCDEFGHIJ':
        print(f"Row {row}: ", end="")
        for seat_num in range(1, 16):
            seat = f"{row}{seat_num:02}"
            print(" X" if seats[seat] == "booked" else f"{seat_num:2}", end=" ")
        print()

# Booking Functions
def view_available_seats(user):
    if not user:
        print("Error: User must be logged in!")
        return
    
    print("\nAvailable Shows:")
    for show_id, show in shows.items():
        movie = movies.get(show['movie_id'], {})
        print(f"{show_id}: {movie.get('title')} | {show['date']} {show['time']} | {show['city']}")
    
    try:
        show_id = int(input("Enter show ID: "))
        show = shows.get(show_id)
        if not show:
            print("Invalid show ID!")
            return
        if 'seats' not in show:
            print("Error: No seat data available for this show!")
            return
    except ValueError:
        print("Invalid input!")
        return
    
    print(f"\nSeat Map for Show {show_id}:")
    display_seat_matrix(show['seats'])

def book_tickets(user):
    if not user:
        print("Error: User must be logged in!")
        return
    
    print("\nAvailable Shows:")
    for show_id, show in shows.items():
        movie = movies.get(show['movie_id'], {})
        print(f"{show_id}: {movie.get('title')} | {show['date']} {show['time']} | {show['city']}")
    
    try:
        show_id = int(input("Enter show ID: "))
        show = shows.get(show_id)
        if not show:
            print("Invalid show ID!")
            return
        if 'seats' not in show:
            print("Error: No seats available for this show!")
            return
    except ValueError:
        print("Invalid input!")
        return
    
    display_seat_matrix(show['seats'])
    
    selected_seats = input("Enter seats to book (comma separated): ").upper().replace(" ", "").split(",")
    
    invalid_seats = [s for s in selected_seats if s not in show['seats']]
    if invalid_seats:
        print(f"Invalid seats: {', '.join(invalid_seats)}")
        return
    
    unavailable = [s for s in selected_seats if show['seats'][s] != "available"]
    if unavailable:
        print(f"Seats already booked: {', '.join(unavailable)}")
        return
    
    total = len(selected_seats) * show['price']
    total, coupon_code = apply_coupon(total)
    
    print(f"\nFinal amount to pay: ₹{total:.2f}")
    confirm = input("Confirm booking? (y/n): ").lower()
    if confirm != 'y':
        print("Booking cancelled")
        return
    
    # Deduct amount from user's wallet
    if users[user['email']]['wallet_balance'] < total:
        print("Insufficient wallet balance!")
        return
    users[user['email']]['wallet_balance'] -= total
    
    print("\n=== Payment Options ===")
    print("1. Credit/Debit Card")
    print("2. UPI")
    print("3. Wallet")
    
    payment_method = input("Select payment method (1-3): ").strip()
    payment_details = {}
    
    if payment_method == "1":
        while True:
            card = input("Enter card number (16 digits): ").strip()
            if is_valid_card(card):
                break
            print("Invalid card number!")
        
        expiry = input("Enter expiry (MM/YY): ").strip()
        cvv = input("Enter CVV: ").strip()
        while not is_valid_cvv(cvv):
            print("Invalid CVV!")
            cvv = input("Enter CVV: ").strip()
        
        payment_details = {
            "type": "card",
            "card": card,
            "expiry": expiry,
            "cvv": cvv
        }
    elif payment_method == "2":
        upi = input("Enter UPI ID (e.g., example@upi): ").strip()
        payment_details = {
            "type": "upi",
            "upi": upi
        }
    elif payment_method == "3":
        phone = input("Enter wallet phone number: ").strip()
        while not is_valid_phone(phone):
            print("Invalid phone number!")
            phone = input("Enter wallet phone number: ").strip()
        payment_details = {
            "type": "wallet",
            "phone": phone
        }
    else:
        print("Invalid payment method!")
        return
    
    for seat in selected_seats:
        show['seats'][seat] = "booked"
    
    booking_id = len(bookings) + 1
    booking_data = {
        "user_email": user['email'],
        "show_id": show_id,
        "seats": selected_seats,
        "total": total,
        "status": "confirmed",
        "payment_method": payment_details,
        "coupon_used": coupon_code,
        "discount": (len(selected_seats) * show['price'] - total),
        "invoice": None
    }
    booking_data["invoice"] = generate_invoice(booking_id, booking_data)
    bookings[booking_id] = booking_data
    
    print(f"\n{booking_data['invoice']}")
    print("Booking successful!")

def view_booking_history(user):
    if not user:
        print("Error: User must be logged in!")
        return
    
    user_bookings = {k: v for k, v in bookings.items() if v['user_email'] == user['email']}
    
    if not user_bookings:
        print("No bookings found!")
        return
    
    print("\nYour Bookings:")
    for bid, details in user_bookings.items():
        show = shows[details['show_id']]
        movie = movies[show['movie_id']]
        print(f"{bid}: {movie['title']} - {len(details['seats'])} seats - ₹{details['total']:.2f}")
    
    bid = input("Enter booking ID to view details (or leave blank): ")
    if bid:
        try:
            bid = int(bid)
            booking = bookings.get(bid)
            if booking and booking['user_email'] == user['email']:
                print(booking['invoice'])

                while True:
                    print("\nBooking Options:")
                    print("1. Resend confirmation email")
                    print("2. Regenerate PDF ticket")
                    print("3. Regenerate QR code")
                    print("4. Cancel Booking")
                    print("5. Return to main menu")
                    sub_choice = input("Select option: ").strip()
                    
                    if sub_choice == "1":
                        email_body = f"""Dear {user['name']},
                        Your booking details:{booking['invoice']}"""
                        send_email(
                            user['email'],
                            f"Resending Booking Confirmation - {bid}",
                            email_body
                        )
                    elif sub_choice == "2":
                        pdf_filename = f"booking_{bid}_regenerated.pdf"
                        if generate_pdf(booking['invoice'], pdf_filename):
                            print(f"PDF regenerated: {pdf_filename}")
                    elif sub_choice == "3":
                        qr_filename = f"booking_{bid}_regenerated_qrcode.png"
                        qr_data = f"""Booking ID: {bid}
Show ID: {booking['show_id']}
Seats: {', '.join(booking['seats'])}"""
                        if generate_qr_code(qr_data, qr_filename):
                            print(f"QR Code regenerated: {qr_filename}")
                    elif sub_choice == "4":
                        # Cancel booking and refund
                        if booking["status"] == "confirmed":
                            users[user['email']]['wallet_balance'] += booking["total"]
                            booking["status"] = "canceled"
                            # Mark seats as available again
                            show = shows[booking['show_id']]
                            for seat in booking['seats']:
                                show['seats'][seat] = "available"
                            print(f"Booking canceled. Refunded ₹{booking['total']:.2f} to your wallet.")
                        else:
                            print("Booking is already canceled or refunded.")
                    elif sub_choice == "5":
                        break
                    else:
                        print("Invalid choice!")
            else:
                print("Invalid booking ID!")
        except ValueError:
            print("Invalid input!")

# Main System Interface
def main():
    current_admin = None
    current_user = None
    load_movies_and_shows()
    
    while True:
        print("\n===== ONLINE MOVIE TICKET BOOKING SYSTEM =====")
        print("1. Customer")
        print("2. Admin")
        print("3. Exit")
        
        main_choice = input("Select option: ").strip()
        
        if main_choice == "1":
            while True:
                print("\n===== CUSTOMER MENU =====")
                print("1. User Register")
                print("2. User Login")
                print("3. Search Movie")
                print("4. Filter Movie")
                print("5. View Available Seats")
                print("6. Book Tickets")
                print("7. View Booking History")
                print("8. View Movies & Shows")
                print("9. Back to Main Menu")
                
                customer_choice = input("Select option: ").strip()
                
                if customer_choice == "1":
                    register_user()
                elif customer_choice == "2":
                    current_user = user_login()
                elif customer_choice == "3":
                    if current_user:
                        search_movies(current_user)
                    else:
                        print("Error: User login required!")
                elif customer_choice == "4":
                    if current_user:
                        filter_movies(current_user)
                    else:
                        print("Error: User login required!")
                elif customer_choice == "5":
                    if current_user:
                        view_available_seats(current_user)
                    else:
                        print("Error: User login required!")
                elif customer_choice == "6":
                    if current_user:
                        book_tickets(current_user)
                    else:
                        print("Error: User login required!")
                elif customer_choice == "7":
                    if current_user:
                        view_booking_history(current_user)
                    else:
                        print("Error: User login required!")
                elif customer_choice == "8":
                    if current_user:
                        view_movies_and_shows(current_user)
                    else:
                        print("Error: User login required!")
                elif customer_choice == "9":
                    break
                else:
                    print("Invalid choice!")
        
        elif main_choice == "2":
            while True:
                print("\n===== ADMIN MENU =====")
                print("1. Admin Login")
                print("2. Add Movie")
                print("3. Remove Movie")
                print("4. Add Show")
                print("5. Update Show")
                print("6. Cancel Show")
                print("7. View Total Bookings / Revenue")
                print("8. Manage Users & Bookings")
                print("9. Track Seat Availability")
                print("10. Back to Main Menu")
                
                admin_choice = input("Select option: ").strip()
                
                if admin_choice == "1":
                    current_admin = admin_login()
                elif admin_choice == "2":
                    add_movie(current_admin)
                elif admin_choice == "3":
                    remove_movie(current_admin)
                elif admin_choice == "4":
                    add_show(current_admin)
                elif admin_choice == "5":
                    update_show(current_admin)
                elif admin_choice == "6":
                    cancel_show(current_admin)
                elif admin_choice == "7":
                    if current_admin:
                        view_total_bookings_revenue(current_admin)
                    else:
                        print("Error: Admin login required!")
                elif admin_choice == "8":
                    if current_admin:
                        manage_users_bookings(current_admin)
                    else:
                        print("Error: Admin login required!")
                elif admin_choice == "9":
                    if current_admin:
                        track_seat_availability(current_admin)
                    else:
                        print("Error: Admin login required!")
                elif admin_choice == "10":
                    break
                else:
                    print("Invalid choice!")
        
        elif main_choice == "3":
            print("Thank you for using our system!")
            break
        
        else:
            print("Invalid choice!")

if __name__ == "__main__":
    main()