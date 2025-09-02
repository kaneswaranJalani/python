import os
from datetime import datetime

class AirlineSystem:
    def __init__(self):
        self.flights = {}
        self.bookings = {}
        self.cancellations = {}
        self.load_flights()
        self.load_bookings()
        self.load_cancellations()
    
    def load_flights(self):
        """Load flight data from flights.txt file"""
        try:
            if not os.path.exists("flights.txt"):
                print("Warning: flights.txt not found. Creating a new file.")
                with open("flights.txt", "w") as f:
                    f.write("F101,Colombo,Chennai,5\nF102,Colombo,Delhi,3")
                print("Sample flights added to flights.txt")
            
            with open("flights.txt", "r") as file:
                for line in file:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        flight_no, origin, destination, seats = line.split(',')
                        self.flights[flight_no] = {
                            'origin': origin,
                            'destination': destination,
                            'seats': int(seats)
                        }
                    except ValueError:
                        print(f"Warning: Invalid data format in flights.txt: {line}")
            
            if not self.flights:
                print("Warning: No flights found in flights.txt")
                
        except Exception as e:
            print(f"Error loading flights: {e}")
    
    def load_bookings(self):
        """Load existing bookings from bookings.txt"""
        try:
            if os.path.exists("bookings.txt"):
                with open("bookings.txt", "r") as file:
                    for line in file:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            booking_id, flight_no, passenger_name, date = line.split(',')
                            if flight_no not in self.bookings:
                                self.bookings[flight_no] = []
                            self.bookings[flight_no].append({
                                'booking_id': booking_id,
                                'passenger_name': passenger_name,
                                'date': date
                            })
                        except ValueError:
                            print(f"Warning: Invalid data format in bookings.txt: {line}")
        except Exception as e:
            print(f"Error loading bookings: {e}")
    
    def load_cancellations(self):
        """Load existing cancellations from cancellations.txt"""
        try:
            if os.path.exists("cancellations.txt"):
                with open("cancellations.txt", "r") as file:
                    for line in file:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            cancellation_id, booking_id, flight_no, passenger_name, date = line.split(',')
                            if flight_no not in self.cancellations:
                                self.cancellations[flight_no] = []
                            self.cancellations[flight_no].append({
                                'cancellation_id': cancellation_id,
                                'booking_id': booking_id,
                                'passenger_name': passenger_name,
                                'date': date
                            })
                        except ValueError:
                            print(f"Warning: Invalid data format in cancellations.txt: {line}")
        except Exception as e:
            print(f"Error loading cancellations: {e}")
    
    def display_flights(self):
        """Display all available flights"""
        if not self.flights:
            print("No flights available.")
            return
        
        print("\nAvailable Flights:")
        print("Flight No.\tOrigin\t\tDestination\tAvailable Seats")
        print("-" * 60)
        for flight_no, details in self.flights.items():
            print(f"{flight_no}\t\t{details['origin']}\t\t{details['destination']}\t\t{details['seats']}")
    
    def book_ticket(self):
        """Book a ticket for a passenger"""
        self.display_flights()
        
        flight_no = input("\nEnter flight number: ").strip()
        if flight_no not in self.flights:
            print("Error: Invalid flight number.")
            return
        
        if self.flights[flight_no]['seats'] <= 0:
            print("Error: No seats available on this flight.")
            return
        
        passenger_name = input("Enter passenger name: ").strip()
        if not passenger_name:
            print("Error: Passenger name cannot be empty.")
            return
        
        # Generate booking ID
        booking_id = f"B{len(self.bookings.get(flight_no, [])) + 1:03d}"
        booking_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Update flight seats
        self.flights[flight_no]['seats'] -= 1
        
        # Add to bookings
        if flight_no not in self.bookings:
            self.bookings[flight_no] = []
        
        self.bookings[flight_no].append({
            'booking_id': booking_id,
            'passenger_name': passenger_name,
            'date': booking_date
        })
        
        # Save to file
        try:
            with open("bookings.txt", "a") as file:
                file.write(f"{booking_id},{flight_no},{passenger_name},{booking_date}\n")
            
            # Update flights file
            self.update_flights_file()
            
            print(f"Booking successful! Your booking ID is: {booking_id}")
        except Exception as e:
            print(f"Error saving booking: {e}")
    
    def cancel_ticket(self):
        """Cancel a booked ticket"""
        if not self.bookings:
            print("No bookings to cancel.")
            return
        
        booking_id = input("Enter booking ID to cancel: ").strip()
        
        # Find the booking
        found_booking = None
        flight_to_cancel = None
        
        for flight_no, bookings in self.bookings.items():
            for booking in bookings:
                if booking['booking_id'] == booking_id:
                    found_booking = booking
                    flight_to_cancel = flight_no
                    break
            if found_booking:
                break
        
        if not found_booking:
            print("Error: Booking ID not found.")
            return
        
        # Update flight seats
        self.flights[flight_to_cancel]['seats'] += 1
        
        # Remove from bookings
        self.bookings[flight_to_cancel] = [b for b in self.bookings[flight_to_cancel] 
                                         if b['booking_id'] != booking_id]
        
        # Add to cancellations
        cancellation_id = f"C{len(self.cancellations.get(flight_to_cancel, [])) + 1:03d}"
        cancellation_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if flight_to_cancel not in self.cancellations:
            self.cancellations[flight_to_cancel] = []
        
        self.cancellations[flight_to_cancel].append({
            'cancellation_id': cancellation_id,
            'booking_id': booking_id,
            'passenger_name': found_booking['passenger_name'],
            'date': cancellation_date
        })
        
        # Save to files
        try:
            with open("cancellations.txt", "a") as file:
                file.write(f"{cancellation_id},{booking_id},{flight_to_cancel},{found_booking['passenger_name']},{cancellation_date}\n")
            
            # Update bookings file
            with open("bookings.txt", "w") as file:
                for flight_no, bookings in self.bookings.items():
                    for booking in bookings:
                        file.write(f"{booking['booking_id']},{flight_no},{booking['passenger_name']},{booking['date']}\n")
            
            # Update flights file
            self.update_flights_file()
            
            print(f"Cancellation successful! Cancellation ID: {cancellation_id}")
        except Exception as e:
            print(f"Error processing cancellation: {e}")
    
    def update_flights_file(self):
        """Update the flights.txt file with current seat availability"""
        try:
            with open("flights.txt", "w") as file:
                for flight_no, details in self.flights.items():
                    file.write(f"{flight_no},{details['origin']},{details['destination']},{details['seats']}\n")
        except Exception as e:
            print(f"Error updating flights file: {e}")
    
    def generate_report(self):
        """Generate a daily report of bookings and cancellations"""
        try:
            with open("report.txt", "w") as file:
                file.write("AIRLINE RESERVATION SYSTEM - DAILY REPORT\n")
                file.write("=" * 50 + "\n")
                file.write(f"Report generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                # Flight status
                file.write("FLIGHT STATUS:\n")
                file.write("-" * 30 + "\n")
                for flight_no, details in self.flights.items():
                    file.write(f"{flight_no}: {details['seats']} seats available\n")
                file.write("\n")
                
                # Bookings summary
                total_bookings = sum(len(bookings) for bookings in self.bookings.values())
                file.write(f"TOTAL BOOKINGS: {total_bookings}\n")
                file.write("-" * 30 + "\n")
                for flight_no, bookings in self.bookings.items():
                    file.write(f"{flight_no}: {len(bookings)} bookings\n")
                file.write("\n")
                
                # Cancellations summary
                total_cancellations = sum(len(cancels) for cancels in self.cancellations.values())
                file.write(f"TOTAL CANCELLATIONS: {total_cancellations}\n")
                file.write("-" * 30 + "\n")
                for flight_no, cancels in self.cancellations.items():
                    file.write(f"{flight_no}: {len(cancels)} cancellations\n")
                file.write("\n")
                
                # Detailed bookings
                file.write("DETAILED BOOKINGS:\n")
                file.write("-" * 30 + "\n")
                for flight_no, bookings in self.bookings.items():
                    for booking in bookings:
                        file.write(f"Flight: {flight_no}, Booking ID: {booking['booking_id']}, Passenger: {booking['passenger_name']}, Date: {booking['date']}\n")
                file.write("\n")
                
                # Detailed cancellations
                file.write("DETAILED CANCELLATIONS:\n")
                file.write("-" * 30 + "\n")
                for flight_no, cancels in self.cancellations.items():
                    for cancel in cancels:
                        file.write(f"Flight: {flight_no}, Cancellation ID: {cancel['cancellation_id']}, Booking ID: {cancel['booking_id']}, Passenger: {cancel['passenger_name']}, Date: {cancel['date']}\n")
            
            print("Daily report generated successfully: report.txt")
        except Exception as e:
            print(f"Error generating report: {e}")
    
    def search_flights_to_destination(self, destination, flights=None, results=None):
        """Recursive function to find all flights to a given destination"""
        if flights is None:
            flights = list(self.flights.items())
            results = []
        
        if not flights:
            return results
        
        flight_no, details = flights[0]
        if details['destination'].lower() == destination.lower():
            results.append(flight_no)
        
        return self.search_flights_to_destination(destination, flights[1:], results)
    
    def search_menu(self):
        """Menu for searching flights to a destination"""
        destination = input("Enter destination to search: ").strip()
        if not destination:
            print("Error: Destination cannot be empty.")
            return
        
        results = self.search_flights_to_destination(destination)
        
        if not results:
            print(f"No flights found to {destination}.")
        else:
            print(f"Flights to {destination}:")
            for flight_no in results:
                details = self.flights[flight_no]
                print(f"{flight_no}: {details['origin']} to {details['destination']} ({details['seats']} seats available)")

def main():
    system = AirlineSystem()
    
    while True:
        print("\nAIRLINE RESERVATION AND TICKETING SYSTEM")
        print("1. Display available flights")
        print("2. Book a ticket")
        print("3. Cancel a booking")
        print("4. Search flights to destination")
        print("5. Generate daily report")
        print("6. Exit")
        
        choice = input("Enter your choice (1-6): ").strip()
        
        if choice == "1":
            system.display_flights()
        elif choice == "2":
            system.book_ticket()
        elif choice == "3":
            system.cancel_ticket()
        elif choice == "4":
            system.search_menu()
        elif choice == "5":
            system.generate_report()
        elif choice == "6":
            print("Thank you for using the Airline Reservation System!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()