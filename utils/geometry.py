def point_in_roi(point, roi_rect):
    """
    Check if a point is inside a ROI rectangle
    
    Args:
        point (tuple): (x, y) coordinates
        roi_rect (tuple): (x, y, width, height) of ROI
        
    Returns:
        bool: True if point is inside ROI
    """
    px, py = point
    rx, ry, rw, rh = roi_rect
    return rx <= px <= rx + rw and ry <= py <= ry + rh


def get_detection_center(bbox):
    """
    Calculate center point of a bounding box
    
    Args:
        bbox: Bounding box coordinates [x1, y1, x2, y2]
        
    Returns:
        tuple: (center_x, center_y)
    """
    x1, y1, x2, y2 = bbox
    center_x = int((x1 + x2) / 2)
    center_y = int((y1 + y2) / 2)
    return (center_x, center_y)