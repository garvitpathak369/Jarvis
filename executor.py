from actions import (
    open_app,
    close_app,
    search_web,
    open_website,
    take_screenshot,
    shutdown_system,
    restart_system,
    sleep_system,
    lock_system,
    control_volume,
    create_file,
    delete_file,
    rename_file,
    scroll_page  # NEW IMPORT
)


class Executor:
    def __init__(self):
        self._actions = {
            "open_app": open_app,
            "close_app": close_app,
            "search_web": search_web,
            "open_website": open_website,
            "take_screenshot": take_screenshot,
            "shutdown_system": shutdown_system,
            "restart_system": restart_system,
            "sleep_system": sleep_system,
            "lock_system": lock_system,
            "control_volume": control_volume,
            "create_file": create_file,
            "delete_file": delete_file,
            "rename_file": rename_file,
            "scroll_page": scroll_page,  # NEW ACTION ADDED
        }

    def execute(self, action_payload: dict) -> dict:
        if not isinstance(action_payload, dict):
            return {
                "success": False,
                "message": "Invalid payload format. Payload must be a dictionary.",
                "data": {}
            }

        action_name = action_payload.get("action")
        params = action_payload.get("params", {})

        if not action_name:
            return {
                "success": False,
                "message": "Missing 'action' key in payload.",
                "data": {}
            }

        action_func = self._actions.get(action_name)
        if not action_func:
            return {
                "success": False,
                "message": f"Action '{action_name}' is not registered.",
                "data": {}
            }

        if not isinstance(params, dict):
            return {
                "success": False,
                "message": "Action parameters 'params' must be a dictionary.",
                "data": {}
            }

        try:
            result = action_func(**params)
            return result
        except TypeError as te:
            return {
                "success": False,
                "message": f"Invalid arguments passed to action '{action_name}': {str(te)}",
                "data": {"error": str(te)}
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Unhandled error executing action '{action_name}': {str(e)}",
                "data": {"error": str(e)}
            }