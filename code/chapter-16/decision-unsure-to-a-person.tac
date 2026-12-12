reply_check = Decision {
    provider = "typesafe",
    model = "jev-1.14.0",
    questions = {
        safe_to_send = question.yes_no { "The reply is safe to send.", yes_above = 0.85, no_below = 0.3 },
    }
}

Mocks {
    reply_check = { temporal = { { safe_to_send = 0.6 }, { safe_to_send = 0.99 } } }
}

Procedure {
    input = { draft_reply = field.string{default = "Thanks."} },
    output = { verdict = field.string{required = true}, send = field.boolean{required = true} },
    function(input)
        local answers = reply_check(input.draft_reply)
        local verdict = answers.safe_to_send.verdict

        local send = verdict == "yes"
        if verdict == "unsure" then
            send = Human.approve({ message = "Send this reply?", artifact = input.draft_reply })
        end

        return { verdict = verdict, send = send }
    end
}

Specification([[
Feature: An unsure answer goes to a person
  Scenario: The saved answer is used after the person answers
    Given the human answers approval requests only after the procedure resumes
    And the procedure has started
    When the procedure runs
    Then the procedure should be waiting for a person
    When the procedure resumes
    Then the procedure should complete successfully
    And the output verdict should be "unsure"
    And the output send should be true
]])
