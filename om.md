# ShopEase E-Commerce System — Debugging Report

This document identifies, explains, and provides the fix for all 17 bugs found in the ShopEase full-stack application (Frontend, Node.js Backend, and Python Backend).

---

## 🟢 Frontend Bugs (`frontend/`)

### 1. Incorrect Cart Total calculation
- **Identification:** The cart total was always showing the price of only the last item added.
- **Explanation:** The `reduce` function in `updateCartUI` was returning only `item.price * item.qty` inside the callback, ignoring the accumulator (`sum`).
- **Fix:** Changed the `reduce` callback to `sum + item.price * item.qty`.

### 2. "Newest First" Sorting Logic Error
- **Identification:** Selecting "Newest First" showed the oldest products at the top.
- **Explanation:** The sort comparator was using `a.id - b.id` (ascending), but since higher IDs represent newer products, it needed to be `b.id - a.id` (descending).
- **Fix:** Swapped the comparator to `b.id - a.id`.

### 3. Account Creation Password Mismatch
- **Identification:** Users could create accounts even if the "Password" and "Confirm Password" fields didn't match.
- **Explanation:** The code used an assignment operator (`=`) instead of a comparison operator (`!==`) in the `if` statement, causing it to almost always evaluate to true.
- **Fix:** Updated the logic to `if (pass !== confirm)` with a proper error message and return.

### 4. Search Results ignore active Category
- **Identification:** Searching for a product would return results from the entire catalog but leave a specific category tab highlighted.
- **Explanation:** The search logic didn't reset the "active category" state, leading to a mismatched UI.
- **Fix:** Updated `searchProducts()` to reset the active category to 'All' and update the tab UI accordingly.

### 5. "Proceed to Checkout" always prompts for Login
- **Identification:** Even logged-in users were forced to see the login modal when checking out.
- **Explanation:** The `checkout()` function didn't check for an existing session before calling `openLogin()`.
- **Fix:** Added a check for `currentUser`. If logged in, the order is processed immediately; otherwise, the login modal is shown.

### 6. CSS Layout and Responsive Bugs
- **Identification:** Layout overflow on certain screens and broken mobile styles.
- **Explanation:** `box-sizing` was set to `content-box` (causing padding to expand dimensions), and there was a syntax typo (`1.4rem s`) in the media queries.
- **Fix:** Set `box-sizing: border-box`, fixed the typo, and restored the broken shimmer animation timing.

---

## 🔵 Node.js Backend Bugs (`backend-nodejs/`)

### 7. Global `express.json()` Middleware missing
- **Identification:** All POST and PATCH requests were failing because the server couldn't read the request body.
- **Explanation:** The middleware required to parse JSON bodies was commented out in `server.js`.
- **Fix:** Uncommented `app.use(express.json())`.

### 8. Product Fetching Type Mismatch
- **Identification:** Fetching a single product by ID always returned a 404 error.
- **Explanation:** The route parameter was a string, but the ID in the data array was an integer. Strict equality (`===`) failed.
- **Fix:** Wrapped the ID in `parseInt()` to ensure a proper match.

### 9. Stock Update Field Error
- **Identification:** Updating stock actually changed the product's price.
- **Explanation:** The `PATCH /api/products/:id/stock` route was incorrectly updating `product.price` instead of `product.stock`.
- **Fix:** Changed the mutation line to `product.stock -= qty`.

### 10. Admin Revenue Typo
- **Identification:** The Admin Dashboard always showed ₹0 total revenue.
- **Explanation:** The revenue calculation used a filter for status `'deliver'`, but the actual status used in the system is `'delivered'`.
- **Fix:** Corrected the status string to `'delivered'`.

### 11. Coupon Logic bypassed
- **Identification:** Coupons were applied but the final order total remained the same as the subtotal.
- **Explanation:** The code calculated the discount but never subtracted it from the final `total` variable.
- **Fix:** Updated calculation to `total = subtotal - discount`.

### 12. CORS Header Missing
- **Identification:** Frontend was unable to connect to the API due to "CORS blocked" errors.
- **Explanation:** The server wasn't sending the necessary headers to allow cross-origin requests.
- **Fix:** Installed and enabled the `cors` middleware.

---

## 🐍 Python Flask Backend Bugs (`backend-python/`)

### 13. Product Fetching Type Mismatch
- **Identification:** Fetching a product by ID returned a 404.
- **Explanation:** Similar to Node.js, the ID was being compared as a string against an integer.
- **Fix:** Cast the `product_id` to `int` in the list comprehension/find logic.

### 14. Stock Update Field Error
- **Identification:** Stock updates were deducting from the price field.
- **Explanation:** The logic used `product["price"] -= qty` instead of `product["stock"]`.
- **Fix:** Changed field name to `product["stock"]`.

### 15. Security Leak: Password in Login Response
- **Identification:** The login API response included the user's plaintext password.
- **Explanation:** The entire user object was returned in the JSON response without filtering sensitive fields.
- **Fix:** Created a `safe_user` dictionary that excludes the `password` field before returning.

### 16. Stats Page Crash (ZeroDivisionError)
- **Identification:** The stats page crashed with a 500 error if no orders had been delivered yet.
- **Explanation:** The code attempted to divide the total revenue by the number of delivered orders without checking if the list was empty.
- **Fix:** Added a conditional ternary check: `(total_rev // len(delivered)) if delivered else 0`.

### 17. CORS Header Missing
- **Identification:** Frontend blocked from calling Python API.
- **Explanation:** Lack of `Access-Control-Allow-Origin` headers.
- **Fix:** Installed `flask-cors` and initialized `CORS(app)`.

---
**Report generated by Antigravity AI**
