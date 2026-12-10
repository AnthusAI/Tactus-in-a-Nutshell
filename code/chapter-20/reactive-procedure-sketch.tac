Inbox { sources = {"email", "heartbeat"}, dedupe_by = "id", when_nothing_matches = "archive", conflict = "all" }
Outbox { channels = { email = {pace = "1m"} } }

On.event "refund_request" {
    source = "email",
    when = contains_any_ignoring_case("subject", {"refund"}),
    handle = function(event)
        Outbox.send {channel = "email", id = "reply-" .. event.id, to = event.from, body = "Refund started."}
    end
}

On.timer "digest" { every = "1d", at = "08:00", timezone = "America/Los_Angeles", handle = function(timer) end }
On.silence "feed_quiet" { source = "heartbeat", after = "15m", handle = function(silence) end }

Procedure { mode = "reactive" }
