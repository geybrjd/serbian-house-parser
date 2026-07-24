from typing import List, Dict
from core.models import House


class MessageFormatter:

    def format_stats(self, stats: Dict[str, int], houses_dict: Dict[str, List[House]] = None) -> str:
        """Статистика: города с домами + ссылки, потом города с нулем"""
        if not stats:
            return "📊 *Нет данных*\nНажмите 🔄 чтобы обновить"

        text = "📊 *Статистика по городам*\n\n"

        # Города с объявлениями
        with_houses = {c: n for c, n in stats.items() if n > 0}
        without_houses = [c for c, n in stats.items() if n == 0]

        if with_houses:
            for city, count in sorted(with_houses.items(), key=lambda x: x[1], reverse=True):
                text += f"🏠 *{city}*: {count}\n"
                # Добавляем ссылки если передан houses_dict
                if houses_dict and city in houses_dict:
                    for h in houses_dict[city][:3]:  # Макс 3 ссылки
                        text += f"  🔗 {h.price:,}€ — [ссылка]({h.link})\n"
                text += "\n"

        if without_houses:
            text += "📭 *Нет объявлений в:*\n"
            text += ", ".join(sorted(without_houses))
            text += f"\n_({len(without_houses)} городов)_"

        text += f"\n\n📈 *Всего:* {sum(stats.values())}"
        return text

    def format_houses_list(self, houses: List[House], city: str, limit: int) -> str:
        if not houses:
            return f"❌ В *{city}* ничего не найдено"

        text = f"🏠 *Дома в {city}* ({min(limit, len(houses))} из {len(houses)})\n{'='*30}\n\n"

        for i, h in enumerate(houses[:limit], 1):
            text += f"*{i}.* {h.title}\n"
            text += f"💰 *{h.price:,}€*"
            if h.area != 'N/A':
                text += f" | 📐 {h.area}"
            text += f"\n🔗 [Ссылка]({h.link})\n"
            text += f"{'─'*20}\n\n"

            if len(text) > 3500:
                text += f"\n... и еще {len(houses) - i} домов"
                break

        return text

    def format_new_houses(self, houses: List[House], is_auto: bool = False) -> str:
        """Форматирование новых домов"""
        if not houses:
            return "📅 *Ежедневная сводка*\n\n✅ Новых объявлений нет" if is_auto else "✅ *Новых объявлений нет*"

        prefix = "📅 *Ежедневная сводка*\n" if is_auto else ""
        text = f"{prefix}🆕 *Найдено {len(houses)} новых домов!*\n{'='*30}\n\n"

        for i, h in enumerate(houses, 1):
            text += f"*{i}.* {h.title}\n"
            text += f"💰 *{h.price:,}€* | 📍 {h.location}"
            if h.area != 'N/A':
                text += f" | 📐 {h.area}"
            text += f"\n🔗 [Ссылка]({h.link})\n{'─'*20}\n\n"

            if len(text) > 3500:
                text += f"\n... и еще {len(houses) - i} домов"
                break

        return text
