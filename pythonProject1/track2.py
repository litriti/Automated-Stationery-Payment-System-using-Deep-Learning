from byte_tracker.tracker.byte_tracker import BYTETracker

class BYTETrackerArgs:
    def __init__(self, track_thresh=0.35, track_buffer=30, mot20=True, match_thresh=0.4, aspect_ratio_thresh=0.3, min_box_area=70):
        self.track_thresh = track_thresh
        self.track_buffer = track_buffer
        self.mot20 = mot20
        self.match_thresh = match_thresh
        self.aspect_ratio_thresh = aspect_ratio_thresh
        self.min_box_area = min_box_area

def create_tracker():
    args = BYTETrackerArgs()
    return BYTETracker(args)
