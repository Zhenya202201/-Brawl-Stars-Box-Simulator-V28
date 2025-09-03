import random
from typing import List, Dict, Optional

class BrawlBoxSimulatorV28:
    # Редкости и базовые шансы (в %)
    RARITY_PROBABILITIES = {
        'Rare': 2.7,
        'Super Rare': 1.2,
        'Epic': 0.59,
        'Mythic': 0.26,
        'Legendary': 0.12,
    }

    # Список бойцов версии 28 (пример, можно расширить)
    BRAWLERS = {
        'Rare': ['Shelly', 'Nita', 'Colt', 'Bull', 'Jessie', 'Brock'],
        'Super Rare': ['Dynamike', 'Bo', 'Tick', '8-Bit'],
        'Epic': ['Piper', 'Pam', 'Frank', 'Tara'],
        'Mythic': ['Mortis', 'Gene', 'Max'],
        'Legendary': ['Spike', 'Crow', 'Leon'],
    }

    # Настройки наград в зависимости от типа бокса
    BOX_REWARD_CONFIG = {
        'Box': {
            'gold_range': (20, 50),
            'power_points_range': (4, 10),
            'power_points_count': (3, 5),
            'multiplier': 1,
        },
        'Big Box': {
            'gold_range': (60, 150),
            'power_points_range': (12, 30),
            'power_points_count': (9, 15),
            'multiplier': 3,
        },
        'Mega Box': {
            'gold_range': (200, 500),
            'power_points_range': (40, 100),
            'power_points_count': (30, 50),
            'multiplier': 10,
        }
    }

    def __init__(self, owned_brawlers: Optional[List[str]] = None):
        # Игрок начинается с Shelly по умолчанию, если список пустой
        if owned_brawlers is None or len(owned_brawlers) == 0:
            self.owned_brawlers = ['Shelly']
        else:
            self.owned_brawlers = owned_brawlers.copy()

        self.gold = 0
        self.power_points: Dict[str, int] = {}  # {brawler_name: points}
        self.pity_counters = {rarity: 0 for rarity in self.RARITY_PROBABILITIES}

    def open_box(self, box_type: str = 'Box') -> Dict:
        """
        Открыть ящик заданного типа (Box, Big Box, Mega Box)
        Возвращает словарь с результатами открытия
        """
        if box_type not in self.BOX_REWARD_CONFIG:
            raise ValueError(f"Неизвестный тип бокса: {box_type}")

        config = self.BOX_REWARD_CONFIG[box_type]
        result = {
            'gold': 0,
            'power_points': {},
            'new_brawler': None,
            'box_type': box_type,
        }

        # 1) Золото
        gold_earned = random.randint(*config['gold_range'])
        self.gold += gold_earned
        result['gold'] = gold_earned

        # 2) Очки силы
        points_num = random.randint(*config['power_points_count'])
        for _ in range(points_num):
            brawler = random.choice(self.owned_brawlers)
            points = random.randint(*config['power_points_range'])
            self.power_points[brawler] = self.power_points.get(brawler, 0) + points
            result['power_points'][brawler] = result['power_points'].get(brawler, 0) + points

        # 3) Попытка получить нового бойца
        new_brawler_obtained = False
        # Проходим редкости с самой высокой до самой низкой, чтобы сначала проверить редких
        for rarity in reversed(list(self.RARITY_PROBABILITIES.keys())):
            self.pity_counters[rarity] += 1
            chance = self.RARITY_PROBABILITIES[rarity] + (self.pity_counters[rarity] * 0.05)  # +0.05% за каждую неудачу
            roll = random.uniform(0, 100)
            if roll < chance:
                # Проверяем доступных бойцов редкости rarity, которых еще нет у игрока
                available = [b for b in self.BRAWLERS[rarity] if b not in self.owned_brawlers]
                if available:
                    new_brawler = random.choice(available)
                    self.owned_brawlers.append(new_brawler)
                    self.pity_counters[rarity] = 0  # сброс пити для этой редкости
                    result['new_brawler'] = {'name': new_brawler, 'rarity': rarity}
                    new_brawler_obtained = True
                    break
                else:
                    # Если все бравлеры этого ранга уже есть, сбрасываем пити
                    self.pity_counters[rarity] = 0

        return result

    def get_owned_brawlers(self) -> List[str]:
        return self.owned_brawlers.copy()

    def get_gold(self) -> int:
        return self.gold

    def get_power_points(self) -> Dict[str, int]:
        return self.power_points.copy()

# Пример использования (демо)
if __name__ == '__main__':
    simulator = BrawlBoxSimulatorV28()

    print("=== Открываем 5 боксов версии 28 Brawl Stars ===")
    for i in range(5):
        box_type = random.choice(['Box', 'Big Box', 'Mega Box'])
        print(f"\nОткрытие {box_type} #{i+1}:")
        result = simulator.open_box(box_type)
        print(f"Золото: +{result['gold']}")
        print(f"Очки силы:")
        for b, pts in result['power_points'].items():
            print(f"  - {b}: +{pts}")
        if result['new_brawler']:
            nb = result['new_brawler']
            print(f"🎉 Получен новый боец: {nb['name']} ({nb['rarity']})")
        else:
            print("Новый боец не выпал.")

    print("\n=== Итоги игрока ===")
    print(f"Всего золота: {simulator.get_gold()}")
    print(f"Бойцы ({len(simulator.get_owned_brawlers())}): {', '.join(simulator.get_owned_brawlers())}")
    print(f"Очки силы (примеры): {dict(list(simulator.get_power_points().items())[:5])}")