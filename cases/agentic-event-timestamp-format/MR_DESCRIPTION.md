# Order events: created_at as epoch milliseconds

The new mobile app (v5) parses timestamps as epoch milliseconds, and ISO strings with
offsets have caused date bugs on Android. This changes `created_at` in order events to
epoch milliseconds and updates the mobile order feed to match.

The mobile app is the only consumer of order events. Tests updated.
