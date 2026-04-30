# Kitchen Portal - Chef Order Management System

## Overview
The Kitchen Portal is a dedicated interface for chefs/kitchen staff to view and manage customer orders in real-time.

## Features
- **Chef Login**: Secure authentication for kitchen staff only
- **Real-time Order Queue**: View all pending customer orders
- **Order Details**: See complete order information including items and quantities
- **Order Status**: Mark orders as ready for delivery
- **Auto-refresh**: Dashboard automatically refreshes every 10 seconds

## Setup Instructions

### 1. Create Chef Users

#### Option A: Using Django Admin
1. Navigate to `http://localhost:8000/admin/`
2. Create a new User (Username: `chef1`, Password: secure password)
3. Go to Kitchen > Chefs
4. Click "Add Chef" and link to the user you just created
5. Enter a unique Employee ID (e.g., "EMP001")
6. Save

#### Option B: Using Management Command
Run the following command to create a chef user:

```bash
python manage.py create_chef chef1 password123 EMP001 --first-name=John --last-name=Doe --email=john@restaurant.com
```

**Command Syntax:**
```bash
python manage.py create_chef <username> <password> <employee_id> [options]

Options:
  --first-name    Chef's first name
  --last-name     Chef's last name
  --email         Chef's email address
```

### 2. Access the Kitchen Portal

1. Navigate to `http://localhost:8000/kitchen/login/`
2. Login with chef credentials (e.g., `chef1` / `password123`)
3. View the kitchen dashboard with all active orders

## Kitchen Portal URLs

- **Login**: `/kitchen/login/`
- **Dashboard**: `/kitchen/dashboard/`
- **Order Details**: `/kitchen/order/<order_id>/`
- **Logout**: `/kitchen/logout/`

## How Chefs Use the Portal

### Dashboard Overview
- See all pending orders in card format
- Each card shows:
  - Order number and time
  - Table number (if applicable)
  - Customer name
  - List of ordered items with quantities
  - Quick action buttons

### Viewing Order Details
1. Click "View Details" on any order card
2. See complete order information
3. View all items with their descriptions and prices
4. Option to mark the order as ready

### Marking Orders as Ready
1. On the dashboard, click "Mark Ready" button, or
2. On the order detail page, click "✓ Mark as Ready"
3. Confirm the action
4. Order will be flagged as complete

### Dashboard Auto-Refresh
The dashboard automatically refreshes every 10 seconds to show new orders.

## Security Features

- **Chef-Only Access**: Only users with Chef profile can access the kitchen portal
- **Role-Based Access**: Uses Django Groups for permission management
- **Session Logout**: Chefs can log out to secure the station
- **CSRF Protection**: All forms protected with CSRF tokens

## Database Models

### Chef Model
```python
Chef:
  - user (OneToOneField to User)
  - employee_id (CharField, unique)
  - is_active (Boolean)
  - created_at (DateTime)
  - updated_at (DateTime)
```

## Troubleshooting

### Chef can't login
- Verify the User account exists in Django Admin
- Check if the Chef profile is linked to the User
- Ensure `is_active` field is True for the Chef

### Orders not showing
- Check if orders exist in the database
- Verify OrderItem records are linked to orders
- Check database connectivity

### Dashboard not auto-refreshing
- Check browser console for JavaScript errors
- Verify the server is running
- Clear browser cache and refresh page

## Future Enhancements

Potential features to add:
- Order status tracking (preparing, ready, delivered)
- Chef assignment to individual orders
- Kitchen notes/special instructions
- Estimated preparation time
- Printer integration for order receipts
- Multi-language support
- Kitchen statistics and analytics

## API Response Format

### Mark Order Ready (AJAX)
**Endpoint:** POST `/kitchen/order/<order_id>/ready/`

**Response:**
```json
{
  "success": true,
  "message": "Order marked as ready",
  "order_id": 1
}
```

## Support
For issues or feature requests, contact the development team.
