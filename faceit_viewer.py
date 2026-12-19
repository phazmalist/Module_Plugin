# meta developer: @phazmalist
__version__ = (0, 1, 0)
from .. import loader, utils
from ..inline.types import InlineCall
import logging
import asyncio
import requests
from datetime import datetime

logger = logging.getLogger(__name__)

FACEIT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


@loader.tds
class FaceitViewer(loader.Module):
    """FACEIT CS2 модуль — профиль, статистика игрока по нику, лайв-матч, трансляция статуса, плейсхолдеры"""

    strings = {
        'name': 'FaceitViewer',

        '_api_key': "<tg-emoji emoji-id=6005570495603282482>🔑</tg-emoji> FACEIT Data API v4 Key: https://developers.faceit.com/apps",
        '_nickname': "<tg-emoji emoji-id=5967548335542767952>💳</tg-emoji> Ваш никнейм на FACEIT",
        '_stream_chat': "<tg-emoji emoji-id=5447510826304959724>💬</tg-emoji> Чат для трансляции (chat_id)",
        '_stream_msg': "<tg-emoji emoji-id=5447510826304959724>💬</tg-emoji> ID сообщения для трансляции",
        '_stream_text': "<tg-emoji emoji-id=6021741567163767583>💾</tg-emoji> Текст трансляции\nПлейсхолдеры:\n{name} - ник\n{status} - статус (лайв/оффлайн)\n{elo} - ELO\n{level} - уровень\n{kd} - K/D\n{winrate} - винрейт",
        '_profile_text': "<tg-emoji emoji-id=6021741567163767583>💾</tg-emoji> Текст профиля\nПлейсхолдеры:\n{name} - ник\n{country} - страна\n{status} - статус\n{elo} - ELO\n{level} - уровень\n{region} - регион\n{kd} - K/D\n{winrate} - винрейт\n{hs} - хедшот %\n{matches} - матчи\n{streak} - текущий стрик",

        'no_api_key': '<tg-emoji emoji-id=5303134392548355140>❌</tg-emoji> <b>API_KEY не настроен!</b>',
        'no_nickname': '<tg-emoji emoji-id=5303134392548355140>❌</tg-emoji> <b>NICKNAME не настроен!</b>',
        'no_api_key_or_nick': '<tg-emoji emoji-id=5303134392548355140>❌</tg-emoji> <b>API_KEY или NICKNAME не настроены!</b>',
        'no_stream_config': '<tg-emoji emoji-id=5303134392548355140>❌</tg-emoji> <b>Не настроен чат или сообщение для трансляции!</b>',
        'profile_not_found': '<tg-emoji emoji-id=5303134392548355140>❌</tg-emoji> <b>Профиль не найден. Проверьте никнейм и API-ключ</b>',
        'no_live': '<tg-emoji emoji-id=5303134392548355140>❌</tg-emoji> <b>Сейчас нет активного матча</b>',
        'enter_match_id': '<tg-emoji emoji-id=5303134392548355140>❌</tg-emoji> <b>Укажите ID матча</b>',
        'match_not_found': '<tg-emoji emoji-id=5303134392548355140>❌</tg-emoji> <b>Матч {} не найден</b>',
        'enter_stats_query': '<tg-emoji emoji-id=5303134392548355140>❌</tg-emoji> <b>Укажите никнейм FACEIT или SteamID64</b>',
        'stats_player_not_found': '<tg-emoji emoji-id=5303134392548355140>❌</tg-emoji> <b>Игрок «{}» не найден</b>',
        'update_failed': '<tg-emoji emoji-id=5303134392548355140>❌</tg-emoji> <b>Не удалось обновить</b>',

        'stream_started': '<tg-emoji emoji-id=6021486789703769089>📡</tg-emoji> <b>Трансляция запущена!</b>\nБудет обновляться в настроенном сообщении',
        'stream_stopped': '<tg-emoji emoji-id=5908934603321642637>🎙</tg-emoji> <b>Трансляция остановлена</b>',
        'stream_not_running': '<tg-emoji emoji-id=5303134392548355140>❌</tg-emoji> <b>Трансляция не запущена</b>',
        'stream_updated': '✅ <b>Сообщение обновлено!</b>',

        'live_now_short': (
            '<tg-emoji emoji-id=5424675936891070474>🎤</tg-emoji> <b>Сейчас в матче!</b>\n\n'
            '<tg-emoji emoji-id=5967548335542767952>💳</tg-emoji> <b>ID матча:</b> <code>{}</code>'
        ),

        'match_info': (
            '<tg-emoji emoji-id=5258508428212445001>🎮</tg-emoji> <b>{competition}</b>\n\n'
            '<tg-emoji emoji-id=6006038041448156880>📝</tg-emoji> <b>{team1}</b> vs <b>{team2}</b>\n'
            '<tg-emoji emoji-id=6021644067111180663>🏆</tg-emoji> <b>Счёт:</b> <code>{score}</code>\n'
            '<tg-emoji emoji-id=5956561916573782596>📄</tg-emoji> <b>Карты:</b> <i>{maps}</i>\n'
            '<tg-emoji emoji-id=5877485980901971030>📊</tg-emoji> <b>Статус:</b> {status}\n\n'
            '<tg-emoji emoji-id=5967548335542767952>💳</tg-emoji> <b>Match ID:</b> <code>{match_id}</code>'
        ),

        'profile_default': (
            '<tg-emoji emoji-id=5255835635704408236>👤</tg-emoji> <b>Профиль FACEIT</b>\n\n'
            '<tg-emoji emoji-id=5879770735999717115>👤</tg-emoji> <b>Ник:</b> <code>{name}</code>\n'
            '<tg-emoji emoji-id=5936017305585586269>🪪</tg-emoji> <b>Страна:</b> <code>{country}</code>\n'
            '<tg-emoji emoji-id=5877485980901971030>📊</tg-emoji> <b>Статус:</b> {status}\n'
            '<tg-emoji emoji-id=6023880246128810031>📅</tg-emoji> <b>Регион:</b> <code>{region}</code>\n'
            '<tg-emoji emoji-id=6021525053567409034>🗃</tg-emoji> <b>ELO:</b> {elo} <b>(ур. {level})</b>\n\n'
            '<tg-emoji emoji-id=5456502069756192095>🕓</tg-emoji> <b>K/D:</b> {kd}\n'
            '<tg-emoji emoji-id=5877485980901971030>📊</tg-emoji> <b>Винрейт:</b> {winrate}%\n'
            '<tg-emoji emoji-id=6021644067111180663>🏆</tg-emoji> <b>Хедшот %:</b> {hs}%\n'
            '<tg-emoji emoji-id=5255971360965930740>🕔</tg-emoji> <b>Матчей:</b> {matches}\n'
            '<tg-emoji emoji-id=5444931419270839381>🏅</tg-emoji> <b>Текущий стрик:</b> {streak}'
        ),

        'live': '<tg-emoji emoji-id=5424675936891070474>🔴 LIVE</tg-emoji>',
        'offline': '<tg-emoji emoji-id=6019508188464814176>🛜</tg-emoji> Не в игре',

        'not_configured': 'Не настроен',
        'not_specified': 'Не указано',
        'info_button': '<tg-emoji emoji-id=5474686055049360097>🔎</tg-emoji> Подробнее',
    }

    strings_ru = strings

    def __init__(self):
        self.config = loader.ModuleConfig(
            loader.ConfigValue(
                'API_KEY',
                None,
                doc=lambda: self.strings('_api_key'),
                validator=loader.validators.Hidden(),
            ),
            loader.ConfigValue(
                'NICKNAME',
                None,
                doc=lambda: self.strings('_nickname'),
            ),
            loader.ConfigValue(
                'stream_chat',
                None,
                doc=lambda: self.strings('_stream_chat'),
            ),
            loader.ConfigValue(
                'stream_msg',
                None,
                doc=lambda: self.strings('_stream_msg'),
            ),
            loader.ConfigValue(
                'stream_text',
                "{name} — {status}\nELO: {elo} (ур. {level})\nK/D: {kd} | Винрейт: {winrate}%",
                doc=lambda: self.strings('_stream_text'),
            ),
            loader.ConfigValue(
                'profile_text',
                None,
                doc=lambda: self.strings('_profile_text'),
            ),
        )

        self.stream_task = None
        self._cached_player = None
        self._cached_stats = None
        self._cache_time = 0
        self._cache_ttl = 60

    async def client_ready(self, client, db):
        self.client = client
        self.db = db
        self.me = await client.get_me()

        self._register_placeholders()

    def _register_placeholders(self):
        try:
            utils.register_placeholder("faceit_name", self.get_faceit_name, "FACEIT никнейм")
            utils.register_placeholder("faceit_status", self.get_faceit_status, "Статус (лайв/оффлайн)")
            utils.register_placeholder("faceit_elo", self.get_faceit_elo, "ELO")
            utils.register_placeholder("faceit_level", self.get_faceit_level, "Уровень FACEIT")
            utils.register_placeholder("faceit_region", self.get_faceit_region, "Регион")
            utils.register_placeholder("faceit_kd", self.get_faceit_kd, "K/D")
            utils.register_placeholder("faceit_winrate", self.get_faceit_winrate, "Винрейт")
            utils.register_placeholder("faceit_hs", self.get_faceit_hs, "Хедшот %")
            utils.register_placeholder("faceit_matches", self.get_faceit_matches, "Кол-во матчей")
            utils.register_placeholder("faceit_streak", self.get_faceit_streak, "Текущий стрик")

            logger.info("FACEIT placeholders registered")
        except Exception as e:
            logger.error(f"Failed to register placeholders: {e}")

    # ---------- http helpers ----------

    def _headers(self):
        api_key = self.config['API_KEY']
        return {"Authorization": f"Bearer {api_key}"} if api_key else {}

    async def _get_cached_player(self, force=False):
        now = datetime.now().timestamp()

        if not force and self._cached_player and (now - self._cache_time) < self._cache_ttl:
            return self._cached_player

        nickname = self.config['NICKNAME']
        if not nickname:
            return None

        url = f"https://open.faceit.com/data/v4/players?nickname={nickname}"

        try:
            response = await asyncio.to_thread(requests.get, url, headers=self._headers())
            if response.status_code == 200:
                data = response.json()
                self._cached_player = data
                self._cache_time = now
                return self._cached_player
        except Exception as e:
            logger.error(f"Failed to get player: {e}")

        return None

    async def _get_cached_stats(self, force=False):
        now = datetime.now().timestamp()

        if not force and self._cached_stats and (now - self._cache_time) < self._cache_ttl:
            return self._cached_stats

        player = await self._get_cached_player()
        if not player:
            return None

        player_id = player.get('player_id')
        url = f"https://open.faceit.com/data/v4/players/{player_id}/stats/cs2"

        try:
            response = await asyncio.to_thread(requests.get, url, headers=self._headers())
            if response.status_code == 200:
                self._cached_stats = response.json()
                return self._cached_stats
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")

        return None

    async def _get_live_match(self):
        # Неофициальный публичный эндпоинт FACEIT (без ключа), как в веб-клиенте.
        # Может измениться без предупреждения — при поломке проверяйте актуальную
        # схему ответа через devtools на faceit.com.
        player = await self._get_cached_player()
        if not player:
            return None

        player_id = player.get('player_id')
        url = f"https://www.faceit.com/api/match/v1/matches/groupByState?userId={player_id}"

        try:
            response = await asyncio.to_thread(
                requests.get, url, headers={"User-Agent": FACEIT_UA}
            )
            if response.status_code != 200:
                return None

            data = response.json()
            payload = data.get('payload') or {}
            for state in ('ONGOING', 'READY'):
                matches = payload.get(state) or []
                if matches:
                    m = matches[0]
                    return {
                        'match_id': m.get('id') or m.get('matchId'),
                        'state': state,
                    }
        except Exception as e:
            logger.error(f"Failed to get live match: {e}")

        return None

    async def _resolve_player(self, query):
        """Находит игрока по нику FACEIT или по SteamID64 (17 цифр).
        Не трогает кэш собственного профиля — используется для чужих лукапов."""
        query = query.strip()
        headers = self._headers()

        if query.isdigit() and len(query) == 17:
            url = f"https://open.faceit.com/data/v4/players?game=cs2&game_player_id={query}"
            try:
                response = await asyncio.to_thread(requests.get, url, headers=headers)
                if response.status_code == 200:
                    return response.json()
            except Exception as e:
                logger.error(f"Failed to resolve player by steamid: {e}")
            return None

        url = f"https://open.faceit.com/data/v4/players?nickname={query}"
        try:
            response = await asyncio.to_thread(requests.get, url, headers=headers)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            logger.error(f"Failed to resolve player by nickname: {e}")

        search_url = f"https://open.faceit.com/data/v4/search/players?nickname={query}&game=cs2&limit=1"
        try:
            response = await asyncio.to_thread(requests.get, search_url, headers=headers)
            if response.status_code == 200:
                items = response.json().get('items', [])
                if items:
                    real_nick = items[0].get('nickname')
                    if real_nick:
                        url2 = f"https://open.faceit.com/data/v4/players?nickname={real_nick}"
                        response2 = await asyncio.to_thread(requests.get, url2, headers=headers)
                        if response2.status_code == 200:
                            return response2.json()
        except Exception as e:
            logger.error(f"Failed to resolve player via search fallback: {e}")

        return None

    async def _fetch_stats_for(self, player_id):
        url = f"https://open.faceit.com/data/v4/players/{player_id}/stats/cs2"
        try:
            response = await asyncio.to_thread(requests.get, url, headers=self._headers())
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            logger.error(f"Failed to fetch stats for {player_id}: {e}")
        return None

    async def _get_live_match_for(self, player_id):
        url = f"https://www.faceit.com/api/match/v1/matches/groupByState?userId={player_id}"
        try:
            response = await asyncio.to_thread(
                requests.get, url, headers={"User-Agent": FACEIT_UA}
            )
            if response.status_code != 200:
                return None
            data = response.json()
            payload = data.get('payload') or {}
            for state in ('ONGOING', 'READY'):
                matches = payload.get(state) or []
                if matches:
                    m = matches[0]
                    return {'match_id': m.get('id') or m.get('matchId'), 'state': state}
        except Exception as e:
            logger.error(f"Failed to get live match for {player_id}: {e}")
        return None

    def _build_profile_text(self, player, stats, status_text, template=None):
        name = player.get('nickname', 'Unknown')
        country = player.get('country') or self.strings('not_specified')
        cs2 = player.get('games', {}).get('cs2', {}) or {}
        elo = cs2.get('faceit_elo', '—')
        level = cs2.get('skill_level', '—')
        region = cs2.get('region', self.strings('not_specified'))

        lifetime = (stats or {}).get('lifetime', {}) or {}
        kd = lifetime.get('Average K/D Ratio', '—')
        winrate = lifetime.get('Win Rate %', '—')
        hs = lifetime.get('Average Headshots %', '—')
        matches = lifetime.get('Matches', '0')
        streak = lifetime.get('Current Win Streak', '0')

        fmt_args = dict(
            name=name,
            country=country,
            status=status_text,
            elo=elo,
            level=level,
            region=region,
            kd=kd,
            winrate=winrate,
            hs=hs,
            matches=matches,
            streak=streak,
        )

        text_template = template or self.strings('profile_default')
        return text_template.format(**fmt_args)

    async def _get_match_info(self, match_id):
        url = f"https://open.faceit.com/data/v4/matches/{match_id}"

        try:
            response = await asyncio.to_thread(requests.get, url, headers=self._headers())
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            logger.error(f"Failed to get match info: {e}")

        return None

    # ---------- config / formatting ----------

    def _check_config(self):
        api_key = self.config['API_KEY']
        nickname = self.config['NICKNAME']

        if not api_key and not nickname:
            return False, self.strings('no_api_key_or_nick')
        elif not api_key:
            return False, self.strings('no_api_key')
        elif not nickname:
            return False, self.strings('no_nickname')

        return True, None

    def _check_stream_config(self):
        return bool(self.config['stream_chat'] and self.config['stream_msg'])

    def _format_status(self, live):
        return self.strings('live') if live else self.strings('offline')

    def _format_match_text(self, match_data):
        comp = match_data.get('competition_name', '—')
        status = match_data.get('status', '—')
        teams = match_data.get('teams', {}) or {}
        f1 = teams.get('faction1', {}).get('name', '—')
        f2 = teams.get('faction2', {}).get('name', '—')

        results = match_data.get('results', {}) or {}
        score = results.get('score', {}) or {}
        score_txt = (
            f"{score.get('faction1', '-')} : {score.get('faction2', '-')}"
            if score else "—"
        )

        maps = ((match_data.get('voting', {}) or {}).get('map', {}) or {}).get('pick', [])
        map_txt = ", ".join(maps) if maps else self.strings('not_specified')

        return self.strings('match_info').format(
            competition=comp,
            status=status,
            team1=f1,
            team2=f2,
            score=score_txt,
            maps=map_txt,
            match_id=match_data.get('match_id', '—'),
        )

    # ---------- placeholders ----------

    async def get_faceit_name(self):
        player = await self._get_cached_player()
        return player.get('nickname', 'Unknown') if player else self.strings('not_configured')

    async def get_faceit_status(self):
        live = await self._get_live_match()
        return self._format_status(live)

    async def get_faceit_elo(self):
        player = await self._get_cached_player()
        if player:
            return str(player.get('games', {}).get('cs2', {}).get('faceit_elo', '—'))
        return self.strings('not_configured')

    async def get_faceit_level(self):
        player = await self._get_cached_player()
        if player:
            return str(player.get('games', {}).get('cs2', {}).get('skill_level', '—'))
        return self.strings('not_configured')

    async def get_faceit_region(self):
        player = await self._get_cached_player()
        if player:
            return player.get('games', {}).get('cs2', {}).get('region', self.strings('not_specified'))
        return self.strings('not_configured')

    async def get_faceit_kd(self):
        stats = await self._get_cached_stats()
        if stats:
            return stats.get('lifetime', {}).get('Average K/D Ratio', '—')
        return self.strings('not_configured')

    async def get_faceit_winrate(self):
        stats = await self._get_cached_stats()
        if stats:
            return stats.get('lifetime', {}).get('Win Rate %', '—')
        return self.strings('not_configured')

    async def get_faceit_hs(self):
        stats = await self._get_cached_stats()
        if stats:
            return stats.get('lifetime', {}).get('Average Headshots %', '—')
        return self.strings('not_configured')

    async def get_faceit_matches(self):
        stats = await self._get_cached_stats()
        if stats:
            return stats.get('lifetime', {}).get('Matches', '0')
        return self.strings('not_configured')

    async def get_faceit_streak(self):
        stats = await self._get_cached_stats()
        if stats:
            return stats.get('lifetime', {}).get('Current Win Streak', '0')
        return self.strings('not_configured')

    # ---------- streaming ----------

    async def _update_stream_message(self):
        player = await self._get_cached_player(force=True)
        if not player:
            return False

        stats = await self._get_cached_stats(force=True)
        live = await self._get_live_match()

        name = player.get('nickname', 'Unknown')
        cs2 = player.get('games', {}).get('cs2', {})
        elo = cs2.get('faceit_elo', '—')
        level = cs2.get('skill_level', '—')

        lifetime = (stats or {}).get('lifetime', {})
        kd = lifetime.get('Average K/D Ratio', '—')
        winrate = lifetime.get('Win Rate %', '—')

        status = self._format_status(live)

        text = self.config['stream_text'].format(
            name=name,
            status=status,
            elo=elo,
            level=level,
            kd=kd,
            winrate=winrate,
        )

        try:
            chat_id = int(self.config['stream_chat'])
            msg_id = int(self.config['stream_msg'])
            await self.client.edit_message(chat_id, msg_id, text)
            return True
        except Exception as e:
            logger.error(f"Failed to update stream: {e}")
            return False

    async def _stream_loop(self):
        try:
            while True:
                await self._update_stream_message()
                await asyncio.sleep(45)
        except asyncio.CancelledError:
            try:
                chat_id = int(self.config['stream_chat'])
                msg_id = int(self.config['stream_msg'])
                await self.client.edit_message(chat_id, msg_id, self.strings('stream_stopped'))
            except Exception:
                pass

    @loader.command(
        doc='- start broadcasting your FACEIT status into a message',
        ru_doc='- запустить авто-трансляцию твоего FACEIT статуса в сообщение',
    )
    async def startfstream(self, message):
        """Запустить трансляцию FACEIT статуса"""
        config_ok, error_msg = self._check_config()
        if not config_ok:
            await utils.answer(message, error_msg)
            return

        if not self._check_stream_config():
            await utils.answer(message, self.strings('no_stream_config'))
            return

        if self.stream_task:
            self.stream_task.cancel()

        self.stream_task = asyncio.create_task(self._stream_loop())
        await utils.answer(message, self.strings('stream_started'))

    @loader.command(
        doc='- stop the status broadcast',
        ru_doc='- остановить трансляцию статуса',
    )
    async def stopfstream(self, message):
        """Остановить трансляцию"""
        if self.stream_task:
            self.stream_task.cancel()
            self.stream_task = None
            await utils.answer(message, self.strings('stream_stopped'))
        else:
            await utils.answer(message, self.strings('stream_not_running'))

    @loader.command(
        doc='- force-update the broadcast message right now',
        ru_doc='- обновить сообщение трансляции прямо сейчас',
    )
    async def updatefstream(self, message):
        """Обновить трансляцию вручную"""
        if not self._check_stream_config():
            await utils.answer(message, self.strings('no_stream_config'))
            return

        success = await self._update_stream_message()
        await utils.answer(
            message,
            self.strings('stream_updated') if success else self.strings('update_failed'),
        )

    # ---------- commands ----------

    @loader.command(
        doc='- your FACEIT profile (nickname taken from module config)',
        ru_doc='- твой профиль FACEIT (ник берётся из настроек модуля)',
    )
    async def fme(self, message):
        """Показать твой профиль FACEIT"""
        config_ok, error_msg = self._check_config()
        if not config_ok:
            await utils.answer(message, error_msg)
            return

        player = await self._get_cached_player(force=True)
        if not player:
            await utils.answer(message, self.strings('profile_not_found'))
            return

        stats = await self._get_cached_stats(force=True)
        live = await self._get_live_match()
        status = self._format_status(live)

        text = self._build_profile_text(player, stats, status, template=self.config['profile_text'])
        photo = player.get('avatar')

        if photo:
            await utils.answer_file(message, photo, caption=text)
        else:
            await utils.answer(message, text)

    @loader.command(
        doc='<FACEIT nickname / SteamID64> - stats of any player by nickname',
        ru_doc='<ник FACEIT / SteamID64> - статистика любого игрока по нику',
    )
    async def fstats(self, message):
        """Показать статистику игрока по нику FACEIT или SteamID64"""
        args = utils.get_args_raw(message)
        if not args:
            await utils.answer(message, self.strings('enter_stats_query'))
            return

        query = args.strip()
        player = await self._resolve_player(query)
        if not player:
            await utils.answer(message, self.strings('stats_player_not_found').format(query))
            return

        player_id = player.get('player_id')
        stats = await self._fetch_stats_for(player_id) if player_id else None
        live = await self._get_live_match_for(player_id) if player_id else None
        status = self._format_status(live)

        text = self._build_profile_text(player, stats, status)
        photo = player.get('avatar')

        if photo:
            await utils.answer_file(message, photo, caption=text)
        else:
            await utils.answer(message, text)

    @loader.command(
        doc='- your current live match, if you are playing right now',
        ru_doc='- твой текущий лайв-матч, если ты сейчас играешь',
    )
    async def fnow(self, message):
        """Показать твой текущий лайв-матч"""
        config_ok, error_msg = self._check_config()
        if not config_ok:
            await utils.answer(message, error_msg)
            return

        live = await self._get_live_match()
        if not live or not live.get('match_id'):
            await utils.answer(message, self.strings('no_live'))
            return

        match_id = live['match_id']
        match_data = await self._get_match_info(match_id)

        if match_data:
            await self.inline.form(
                message=message,
                text=self._format_match_text(match_data),
                reply_markup=[
                    {'text': self.strings('info_button'), 'callback': self.match_info_callback, 'args': (match_id,)}
                ]
            )
        else:
            await utils.answer(message, self.strings('live_now_short').format(match_id))

    @loader.command(
        doc='<match_id> - info about a specific match by its ID',
        ru_doc='<match_id> - информация о конкретном матче по его ID',
    )
    async def fmatch(self, message):
        """Показать информацию о матче по его ID"""
        args = utils.get_args_raw(message)

        if not args:
            await utils.answer(message, self.strings('enter_match_id'))
            return

        await self._send_match_info(message, args.strip())

    async def match_info_callback(self, call, match_id):
        await self._send_match_info(call, match_id, edit=True)

    async def _send_match_info(self, message, match_id, edit=False):
        match_data = await self._get_match_info(match_id)

        if not match_data:
            text = self.strings('match_not_found').format(match_id)
            if edit:
                await message.edit(text=text)
            else:
                await utils.answer(message, text)
            return

        text = self._format_match_text(match_data)

        if edit:
            await message.edit(text=text)
        else:
            await utils.answer(message, text)
