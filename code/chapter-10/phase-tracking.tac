local done = require("tactus.tools.done")

worker = Agent {
  model = "openai/gpt-4o-mini",
  system_prompt = "Do the work, then call done.",
  tools = {done}
}

local function enter_phase(phase_name)
  state.phase = phase_name
  State.append("phase_history", phase_name)
  Log.info("phase changed", {phase = phase_name})
end

Procedure {
  output = {result = field.string{required = true}},
  function(input)
    enter_phase("work")
    repeat worker() until done.called() or Iterations.exceeded(20)

    enter_phase("complete")
    return {result = done.last_result() or ""}
  end
}

Specifications([[
Feature: Phase tracking
  Scenario: The procedure records its phase
    Given the procedure has started
    When the procedure runs
    Then the done tool should be called
    And the state phase should be complete
    And the procedure should complete successfully
]])

Mocks {
  worker = {
    tool_calls = {
      {tool = "done", args = {reason = "finished"}}
    }
  }
}
