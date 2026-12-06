 🚀 **Live Deployed App:** [Sahulat Smart Booking Manager](https://sahulat-hackathon-jkqegnn4kljwkkxdatyqtk.streamlit.app/)
 # Sahulat — Smart Booking Manager & Cost Estimator
**Track:** AI & Data Science (Basic Level) — FemHack 2026

## Problem Statement
Households and operations teams in Karachi need a simple bilingual (English & Roman Urdu) tool to view service bookings, log new bookings, estimate PKR costs with cancellation policies, and analyze operational trends.

## Features
1. **View & Filter Bookings:** Filter 8,073+ bookings by Area, Status, and Channel, view real-time metrics, and export filtered CSV reports.
2. **Add New Booking:** Interactive form with input validation that auto-generates sequential `booking_id` values (`B008074+`) and saves directly to `bookings.csv`.
3. **Cost & Cancellation Estimator:** Uses historical area/service averages plus urgent fee (+Rs. 500) and late-cancellation policy (20% fee if cancelled `< 2 hours` before service).
4. **Visual Insights (3 Charts):** Area demand distribution, Booking status breakdown, and Channel usage with one-line insights.

## Test Case Table
| Test ID | Feature | Input / Action | Expected Output | Status |
| :--- | :--- | :--- | :--- | :--- |
| **TC-01** | View & Filter | Select Area = `DHA`, Status = `Completed` | Displays filtered bookings and updates metrics | Pass |
| **TC-02** | Add New Booking | Enter valid Customer ID, Service, Price `2500`, click Save | Appends new row (`B008074`) to `bookings.csv` | Pass |
| **TC-03** | Error Handling (Empty Input) | Leave Customer ID blank and click Save | Shows error message without crashing | Pass |
| **TC-04** | Cost Estimator (Late Cancel) | Base Price = `3000`, Hours left = `1` | Shows `Rs. 600` (20%) cancellation fee | Pass |
| **TC-05** | Missing CSV File | Rename/remove `bookings.csv` and reload | Displays friendly file-not-found alert safely | Pass |

## AI Tool Declaration
- **Gemini** was used as an AI coding assistant to structure the Streamlit interface, generate visualizations, and draft documentation. All code logic has been reviewed, tested, and verified by the participant.
