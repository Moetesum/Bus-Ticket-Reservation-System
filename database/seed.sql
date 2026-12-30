-- Sample data. Safe to run again: it only adds what is missing.
INSERT INTO buses (operator_name, registration_number, bus_name, seat_capacity) VALUES
  ('Sample Express', 'BT-101', 'Coach A', 32),
  ('Demo Lines', 'BT-202', 'Coach B', 32)
ON CONFLICT (registration_number) DO NOTHING;

INSERT INTO seats (bus_id, seat_number)
SELECT bus_id, n::text FROM buses, generate_series(1, 32) AS n
 WHERE registration_number IN ('BT-101', 'BT-202')
ON CONFLICT (bus_id, seat_number) DO NOTHING;

INSERT INTO routes (origin, destination) VALUES
  ('Karachi', 'Hyderabad'), ('Karachi', 'Sukkur')
ON CONFLICT (origin, destination) DO NOTHING;

-- One trip per bus and route for each of the next 14 days
INSERT INTO schedules (bus_id, route_id, departure_at, arrival_at, fare)
SELECT b.bus_id, r.route_id, t.departs, t.departs + INTERVAL '3 hours', t.fare
  FROM (VALUES ('BT-101', 'Hyderabad', TIME '08:00', 1500),
               ('BT-202', 'Sukkur',    TIME '21:00', 2500)) AS v(reg, city, at, fare)
  JOIN buses b ON b.registration_number = v.reg
  JOIN routes r ON r.origin = 'Karachi' AND r.destination = v.city
 CROSS JOIN generate_series(1, 14) AS d
 CROSS JOIN LATERAL (SELECT (CURRENT_DATE + d + v.at) AT TIME ZONE 'Asia/Karachi' AS departs,
                            v.fare AS fare) AS t
 WHERE NOT EXISTS (SELECT 1 FROM schedules s
                    WHERE s.bus_id = b.bus_id AND s.departure_at = t.departs);
