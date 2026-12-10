local REMEMBERED_EVENT_COUNT = 200
local SILENCE_LIMIT_SECONDS = 900

local function event_was_already_handled(event_id)
    local remembered_event_ids = State.get("remembered_event_ids") or {}
    for _, remembered_event_id in ipairs(remembered_event_ids) do
        if remembered_event_id == event_id then
            return true
        end
    end
    return false
end

local function remember_event_id(event_id)
    local remembered_event_ids = State.get("remembered_event_ids") or {}
    table.insert(remembered_event_ids, event_id)
    while #remembered_event_ids > REMEMBERED_EVENT_COUNT do
        table.remove(remembered_event_ids, 1)
    end
    State.set("remembered_event_ids", remembered_event_ids)
end

Procedure {
    input = {
        kind = field.string{default = "message"},
        id = field.string{default = ""},
        now_epoch = field.number{required = true}
    },
    output = {
        action = field.string{required = true},
        messages_handled = field.number{required = true}
    },
    function(input)
        if input.kind == "tick" then
            local last_message_epoch = State.get("last_message_epoch")
            local alarm_raised = State.get("alarm_raised")
            if last_message_epoch ~= nil and not alarm_raised
                and input.now_epoch - last_message_epoch >= SILENCE_LIMIT_SECONDS then
                State.set("alarm_raised", true)
                return {action = "alarm", messages_handled = State.get("messages_handled") or 0}
            end
            return {action = "idle", messages_handled = State.get("messages_handled") or 0}
        end
        if event_was_already_handled(input.id) then
            return {action = "duplicate", messages_handled = State.get("messages_handled") or 0}
        end
        remember_event_id(input.id)
        State.set("last_message_epoch", input.now_epoch)
        State.set("alarm_raised", false)
        State.increment("messages_handled")
        return {action = "handled", messages_handled = State.get("messages_handled")}
    end
}
