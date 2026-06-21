import datetime

class NetworkSwitcher:
    """
    Decides which network to use:
    ATG 5G vs Galileo LEO satellite
    Mirrors Gogo's multi-orbit switching logic
    """

    def __init__(self):
        self.active_network = "ATG 5G"
        self.switch_history = []
        self.switch_count   = 0

    def evaluate(self, atg_result, leo_result):
        """
        Decide best network based on scores
        ATG 5G preferred over land (lower latency)
        Galileo LEO fallback when ATG unavailable
        """
        atg_score = atg_result["score"]
        leo_score = leo_result["score"]
        previous  = self.active_network
        reason    = ""

        # ATG 5G preferred if score is good
        if atg_score >= 70:
            selected = "ATG 5G"
            reason   = f"ATG 5G preferred over land (score: {atg_score:.0f})"

        # Switch to Galileo if ATG is degraded
        elif atg_score < 70 and leo_score >= 60:
            selected = "Galileo LEO"
            reason   = (f"ATG degraded (score: {atg_score:.0f}) "
                       f"switching to Galileo LEO (score: {leo_score:.0f})")

        # Both degraded - use better one
        elif atg_score >= leo_score:
            selected = "ATG 5G"
            reason   = f"Both degraded - ATG 5G has better score ({atg_score:.0f})"

        else:
            selected = "Galileo LEO"
            reason   = f"Both degraded - Galileo LEO has better score ({leo_score:.0f})"

        # Log switch event
        switched = (selected != previous)
        if switched:
            self.switch_count += 1

        event = {
            "timestamp"      : datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "previous"       : previous,
            "selected"       : selected,
            "atg_score"      : atg_score,
            "leo_score"      : leo_score,
            "switched"       : switched,
            "reason"         : reason
        }
        self.switch_history.append(event)
        self.active_network = selected

        return event

    def get_history(self):
        return self.switch_history

    def get_switch_count(self):
        return self.switch_count

    def get_active_network(self):
        return self.active_network
