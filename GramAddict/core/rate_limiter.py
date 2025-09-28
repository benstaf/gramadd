# GramAddict/core/rate_limiter.py
"""
Multi-window rate limiter for Instagram bot actions
Provides sophisticated rate limiting using multiple overlapping time windows
Configured via command line arguments
"""

import logging
from datetime import datetime, timedelta
from collections import deque
from dataclasses import dataclass
from typing import List, Tuple, Optional

logger = logging.getLogger(__name__)

@dataclass
class RateWindow:
    """Defines a rate limiting window"""
    max_actions: int
    minutes: float
    name: str
    description: Optional[str] = None
    def __post_init__(self):
        # Ensure values are always integers even if config/args pass strings
        self.max_actions = int(self.max_actions)
        self.minutes = float(self.minutes)

class ActionRateTracker:
    """
    Generic rate tracker that can be used for comments, likes, follows, etc.
    Uses multiple sliding windows to provide sophisticated rate limiting
    """
    
    def __init__(self, action_name: str = "action", windows: List[RateWindow] = None):
        self.action_name = action_name
        self.action_timestamps = deque()
        self.windows = windows or []
    
    def add_action(self) -> None:
        """Record a new action timestamp"""
        self.action_timestamps.append(datetime.now())
        logger.debug(f"Recorded {self.action_name} at {datetime.now()}")
    
    def check_rate_limits(self) -> Tuple[bool, str, Optional[str],Optional[float] ]:
        """
        Check all rate limiting windows
        Returns (is_limited, reason, window.name)
        """
        self._clean_old_timestamps()
        now = datetime.now()
        
        for window in self.windows:
            cutoff_time = now - timedelta(minutes=float(window.minutes))
            recent_count = sum(1 for ts in self.action_timestamps if ts >= cutoff_time)
            
            if recent_count >= window.max_actions:
# Oldest action in this window will free a slot
                oldest = min(recent_timestamps)
                next_free_time = oldest + timedelta(minutes=float(window.minutes))
                seconds_left = (next_free_time - now).total_seconds()
                reason = f"{window.name} limit exceeded: {recent_count}/{window.max_actions} {self.action_name}s in {window.minutes}min"
                if window.description:
                    reason += f" ({window.description})"
                return True, reason, window.name, seconds_left
        
        return False, "", None, None



    def check_rate_limits(self) -> Tuple[bool, str, Optional[str], Optional[float]]:
        """
        Check all rate limiting windows
        Returns (is_limited, reason, window.name, seconds_left)
        """
        self._clean_old_timestamps()
        now = datetime.now()

        for window in self.windows:
            cutoff_time = now - timedelta(minutes=float(window.minutes))
            recent_timestamps = [ts for ts in self.action_timestamps if ts >= cutoff_time]
            recent_count = len(recent_timestamps)

            if recent_count >= window.max_actions:
                seconds_left = None
                if recent_timestamps:  # safeguard against empty list
                    oldest = min(recent_timestamps)
                    next_free_time = oldest + timedelta(minutes=float(window.minutes))
                    seconds_left = (next_free_time - now).total_seconds()

                reason = (
                    f"{window.name} limit exceeded: "
                    f"{recent_count}/{window.max_actions} {self.action_name}s "
                    f"in {window.minutes}min"
                )
                if window.description:
                    reason += f" ({window.description})"

                return True, reason, window.name, seconds_left

        return False, "", None, None






    
    def get_window_status(self) -> List[dict]:
        """Get current status of all windows for debugging"""
        self._clean_old_timestamps()
        now = datetime.now()
        status = []
        
        for window in self.windows:
            cutoff_time = now - timedelta(minutes=float(window.minutes))
            recent_count = sum(1 for ts in self.action_timestamps if ts >= cutoff_time)
            status.append({
                'name': window.name,
                'current': recent_count,
                'limit': window.max_actions,
                'minutes': window.minutes,
                'available': max(0, window.max_actions - recent_count)
            })
        
        return status
    
    def _clean_old_timestamps(self) -> None:
        """Remove timestamps older than the longest window"""
        if not self.windows:
            return
        
        max_minutes = max(window.minutes for window in self.windows)
        cutoff = datetime.now() - timedelta(minutes=float(max_minutes))
        
        while self.action_timestamps and self.action_timestamps[0] < cutoff:
            self.action_timestamps.popleft()

class RateLimiterFactory:
    """Factory to create different types of rate limiters from command line args"""
    
    @staticmethod
    def create_comment_limiter(args) -> ActionRateTracker:
        """Create a rate limiter for comments from command line args"""
        windows = [
            RateWindow(
                max_actions=getattr(args, 'comment_burst_limit', 1),
                minutes=getattr(args, 'comment_burst_minutes', 1),
                name="burst",
                description="Prevent rapid-fire commenting"
            ),
            RateWindow(
                max_actions=getattr(args, 'comment_short_limit', 3),
                minutes=getattr(args, 'comment_short_minutes', 5),
                name="short",
                description="Short-term abuse prevention"
            ),
            RateWindow(
                max_actions=getattr(args, 'comment_medium_limit', 8),
                minutes=getattr(args, 'comment_medium_minutes', 15),
                name="medium",
                description="Medium-term pattern detection"
            ),
            RateWindow(
                max_actions=getattr(args, 'comment_hourly_limit', 15),
                minutes=getattr(args, 'comment_hourly_minutes', 60),
                name="hourly",
                description="Hourly engagement limit"
            ),
            RateWindow(
                max_actions=getattr(args, 'comment_daily_limit', 50),
                minutes=getattr(args, 'comment_daily_minutes', 1440),
                name="daily",
                description="Daily activity cap"
            )
        ]
        return ActionRateTracker("comment", windows)
    
    @staticmethod
    def create_like_limiter(args) -> ActionRateTracker:
        """Create a rate limiter for likes from command line args"""
        windows = [
            RateWindow(
                max_actions=getattr(args, 'like_burst_limit', 3),
                minutes=getattr(args, 'like_burst_minutes', 1),
                name="burst",
                description="Allow some like bursts"
            ),
            RateWindow(
                max_actions=getattr(args, 'like_short_limit', 15),
                minutes=getattr(args, 'like_short_minutes', 5),
                name="short",
                description="Natural liking pattern"
            ),
            RateWindow(
                max_actions=getattr(args, 'like_medium_limit', 50),
                minutes=getattr(args, 'like_medium_minutes', 15),
                name="medium",
                description="Sustained engagement"
            ),
            RateWindow(
                max_actions=getattr(args, 'like_hourly_limit', 150),
                minutes=getattr(args, 'like_hourly_minutes', 60),
                name="hourly",
                description="Active hourly liking"
            ),
            RateWindow(
                max_actions=getattr(args, 'like_daily_limit', 800),
                minutes=getattr(args, 'like_daily_minutes', 1440),
                name="daily",
                description="Daily like limit"
            )
        ]
        return ActionRateTracker("like", windows)
    
    @staticmethod
    def create_follow_limiter(args) -> ActionRateTracker:
        """Create a rate limiter for follows from command line args"""
        windows = [
            RateWindow(
                max_actions=getattr(args, 'follow_burst_limit', 1),
                minutes=getattr(args, 'follow_burst_minutes', 2),
                name="burst",
                description="Very slow follow rate"
            ),
            RateWindow(
                max_actions=getattr(args, 'follow_short_limit', 2),
                minutes=getattr(args, 'follow_short_minutes', 10),
                name="short",
                description="Prevent follow spam"
            ),
            RateWindow(
                max_actions=getattr(args, 'follow_medium_limit', 5),
                minutes=getattr(args, 'follow_medium_minutes', 30),
                name="medium",
                description="Conservative following"
            ),
            RateWindow(
                max_actions=getattr(args, 'follow_hourly_limit', 15),
                minutes=getattr(args, 'follow_hourly_minutes', 60),
                name="hourly",
                description="Hourly follow limit"
            ),
            RateWindow(
                max_actions=getattr(args, 'follow_daily_limit', 50),
                minutes=getattr(args, 'follow_daily_minutes', 1440),
                name="daily",
                description="Daily follow cap"
            )
        ]
        return ActionRateTracker("follow", windows)

# Global instances - will be initialized with config
comment_rate_limiter = None
like_rate_limiter = None
follow_rate_limiter = None

def initialize_rate_limiters(args):
    """Initialize rate limiters with command line args - call this from load_config"""
    global comment_rate_limiter, like_rate_limiter, follow_rate_limiter
    
    comment_rate_limiter = RateLimiterFactory.create_comment_limiter(args)
    like_rate_limiter = RateLimiterFactory.create_like_limiter(args)
    follow_rate_limiter = RateLimiterFactory.create_follow_limiter(args)
    
    logger.info("Rate limiters initialized with custom configuration")

# Convenience functions for backward compatibility
def is_comment_rate_limited() -> Tuple[bool, str]:
    """Check if commenting is rate limited"""
    if comment_rate_limiter is None:
        logger.warning("Comment rate limiter not initialized")
        return False, ""
    return comment_rate_limiter.check_rate_limits()

def record_comment() -> None:
    """Record a successful comment"""
    if comment_rate_limiter is not None:
        comment_rate_limiter.add_action()

def is_like_rate_limited() -> Tuple[bool, str]:
    """Check if liking is rate limited"""
    if like_rate_limiter is None:
        logger.warning("Like rate limiter not initialized")
        return False, ""
    return like_rate_limiter.check_rate_limits()

def record_like() -> None:
    """Record a successful like"""
    if like_rate_limiter is not None:
        like_rate_limiter.add_action()

def is_follow_rate_limited() -> Tuple[bool, str]:
    """Check if following is rate limited"""
    if follow_rate_limiter is None:
        logger.warning("Follow rate limiter not initialized")
        return False, ""
    return follow_rate_limiter.check_rate_limits()

def record_follow() -> None:
    """Record a successful follow"""
    if follow_rate_limiter is not None:
        follow_rate_limiter.add_action()

# Debug function
def get_all_rate_limiter_status() -> dict:
    """Get status of all rate limiters for debugging"""
    status = {}
    if comment_rate_limiter:
        status['comments'] = comment_rate_limiter.get_window_status()
    if like_rate_limiter:
        status['likes'] = like_rate_limiter.get_window_status()
    if follow_rate_limiter:
        status['follows'] = follow_rate_limiter.get_window_status()
    return status
