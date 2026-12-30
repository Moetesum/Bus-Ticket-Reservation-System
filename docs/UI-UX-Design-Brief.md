# Bus Ticket Reservation System
## UI/UX Design Brief

## 1. Design objective

Create a clear, trustworthy, responsive web interface that makes it easy for passengers to find a bus trip and reserve seats. Provide administrators with efficient, consistent management screens. The interface should support the academic prototype without implying that external operators or live payment providers are integrated.

## 2. Target users

- Passengers using desktop or mobile browsers.
- Administrators managing bus, route, schedule, and seat information.
- Course evaluators reviewing the complete booking flow and application architecture.

## 3. Design principles

1. **Clarity first:** Make origin, destination, travel date, departure, fare, and seat availability easy to scan.
2. **Visible status:** Distinguish available, selected, reserved, cancelled, and completed states.
3. **Consistent patterns:** Reuse navigation, buttons, forms, tables, alerts, and modal patterns.
4. **Responsive layout:** Support narrow mobile widths and larger desktop screens.
5. **Accessible interaction:** Use semantic labels, keyboard focus, readable contrast, and clear error messages.
6. **Honest feedback:** Show loading, empty, success, and failure states. Never display a booking as confirmed until the backend confirms it.

## 4. Visual direction

Suggested visual style: modern, calm, transport-oriented, and practical.

Suggested palette (adjust after team review):
- Primary navy: `#17324D`
- Action blue: `#2563EB`
- Teal accent: `#0F766E`
- Page background: `#F5F7FA`
- Surface: `#FFFFFF`
- Main text: `#172033`
- Muted text: `#667085`
- Success: `#15803D`
- Warning: `#B45309`
- Error: `#B42318`
- Border: `#DCE2EA`

Use Bootstrap 5 spacing and responsive grid conventions. Maintain sufficient contrast; do not rely on color alone to communicate seat state.

## 5. Information architecture

### Public and passenger navigation
- Home
- Search Trips
- My Bookings (authenticated)
- Profile (authenticated)
- Sign In / Register or Sign Out

### Administrator navigation
- Dashboard
- Buses
- Routes
- Schedules
- Bookings
- Reports
- Sign Out

## 6. Key screens

### 6.1 Home / search
- Header with brand and navigation.
- Main search panel with origin, destination, and travel date.
- Clear primary action: **Search Buses**.
- Short explanatory content about the reservation process.
- Validation for missing fields and same origin/destination.

### 6.2 Search results
Each result should show:
- Operator and bus name;
- origin and destination;
- departure and arrival;
- fare;
- available seat count;
- action to view/select seats.

Include sorting/filtering only if time permits. Show an empty state when no trips match.

### 6.3 Seat selection
- Display a simple bus layout with driver/front orientation.
- Use clear visual states:
  - Available: selectable.
  - Selected: visibly highlighted and labelled.
  - Unavailable: disabled and labelled.
- Provide a compact legend.
- Show selected seat numbers and calculated total.
- Explain that availability is revalidated when booking is submitted.
- On HTTP `409` conflict, show a clear message and refresh the seat map.

### 6.4 Booking review and confirmation
- Show trip, date/time, passenger, seat numbers, and fare breakdown.
- Make the confirmation action explicit.
- Do not ask for card/payment details unless a payment simulation is formally added.
- Show confirmation/reference only after the API reports success.

### 6.5 My bookings
- List upcoming and past/cancelled bookings.
- Show booking reference, route, date/time, seats, total, and status.
- Provide booking details and cancellation action only when eligible.
- Confirm before cancellation.

### 6.6 Authentication
- Registration: name, email, password, confirm password.
- Sign-in: email and password.
- Use field-level validation and a page-level error message for authentication failures.
- Never display or prefill a password.

### 6.7 Administrator dashboard
- Summary cards: active buses, routes, upcoming schedules, confirmed bookings.
- Clear links to management pages.
- Tables with search or pagination if needed.
- Use confirmation dialogs for destructive or status-changing actions.

### 6.8 Admin forms
- Bus form: operator, registration number, bus name, capacity, active status.
- Seat inventory: seat numbers and seat types.
- Route form: origin, destination, optional distance.
- Schedule form: bus, route, departure, arrival, fare, status.
- Show backend validation errors near relevant fields.

## 7. Interaction and component guidance

Reusable components:
- Navbar and role-aware sidebar.
- Search form.
- Schedule result card/table row.
- Seat tile and seat legend.
- Status badge.
- Confirmation dialog.
- Form field with validation message.
- Empty-state panel.
- Loading indicator.
- Toast/alert for success and errors.
- Pagination component if lists become large.

Use buttons with descriptive labels. Avoid icon-only controls unless they have accessible names.

## 8. Responsive behavior

- Mobile: stack search fields, use full-width primary actions, and allow the seat map to scroll horizontally if necessary.
- Tablet: use two-column layouts where space allows.
- Desktop: use a centered content width and persistent admin sidebar.
- Tables should have responsive overflow or switch to compact cards on narrow screens.

## 9. Accessibility requirements

- Every input has a visible label.
- Keyboard users can reach and operate all interactive controls.
- Focus indicators remain visible.
- Text and controls have adequate contrast.
- Seat states use labels/icons/patterns in addition to color.
- Errors are described in text and associated with the relevant field.
- Use semantic headings and landmarks.

## 10. UX states to design

For every data-driven screen, consider:
- Initial state;
- Loading state;
- Success/data state;
- Empty state;
- Validation error;
- Network/server error;
- Authentication/permission error;
- Conflict state (especially seat no longer available).

## 11. Design deliverables

- Low-fidelity wireframes for passenger and admin flows.
- High-fidelity screens for home/search, results, seat selection, booking confirmation, my bookings, sign-in/register, and admin dashboard.
- Responsive variants for mobile and desktop.
- Component styles and state variants.
- Prototype demonstrating search-to-booking and admin schedule creation.

## 12. UX acceptance criteria

A first-time passenger should be able to identify where to search, understand a trip result, select a seat, review the booking, and understand whether the booking succeeded. An administrator should be able to locate the bus, route, and schedule management actions without ambiguity. All critical states and validation messages must be represented in the design.
