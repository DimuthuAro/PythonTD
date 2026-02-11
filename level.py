from state_data import StateData
import state_data
from config import *

class Level:
    """Represents a game level, managing wave enemies and map layout."""
    """Future Implementation: Add level-specific features like unique enemy types, special tiles, or environmental hazards."""
    """ SuperClass for different levels, allowing for unique layouts and wave configurations. """
    # Primary Wave Configurations: generated for 50 waves
    @staticmethod
    def _generate_waves() -> dict[int, list[tuple[dict, int]]]:
        waves: dict[int, list[tuple[dict, int]]] = {}
        for i in range(1, 51):
            parts: list[tuple[dict, int]] = []

            # Basic enemies scale roughly linearly
            basic_count = max(3, int(5 + i * 0.6))
            parts.append((BasicEnemy, basic_count))

            # Introduce Fast enemies early and scale moderately
            if i >= 3:
                fast_count = int(max(0, (i - 2) * 0.4))
                if fast_count > 0:
                    parts.append((FastEnemy, fast_count))

            # Introduce Tank enemies from mid waves
            if i >= 10:
                tank_count = int((i - 9) * 0.18)
                if tank_count > 0:
                    parts.append((TankEnemy, tank_count))

            # Every 10th wave includes a boss (stronger in later waves)
            if i % 10 == 0:
                boss_count = 1 if i < 30 else 2
                parts.insert(0, (BossEnemy, boss_count))

            waves[i] = parts

        return waves

    WAVE_INFO: dict[int, list[tuple[dict, int]]] = _generate_waves()

    def __init__(self, state_data: StateData):
        self.state_data = state_data
        self.current_wave = 0
        self.wave_in_progress = False
        
    def get_wave_count(self) -> int:
        """Get the total number of defined waves."""
        return len(self.WAVE_INFO)
    
    def get_wave_info(self, wave_number: int) -> list[tuple[str, int]]:
        """Get information about a specific wave."""
        if wave_number not in self.WAVE_INFO:
            return []
        
        wave_data = self.WAVE_INFO[wave_number]
        return [(enemy_type["entity_name"], count) for enemy_type, count in wave_data]
