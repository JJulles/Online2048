import random
import string

from flask import request
from flask_socketio import emit, join_room

from main import Arcade2048

MAX_PLAYERS = 2
MAX_MOVEMENTS_BEFORE_SWITCH = 10

rooms = {}        # {room_id: {sid: {'pseudo': str, 'game': Arcade2048, 'step': int, 'won':bool}}
sid_to_room = {}  # {sid: room_id}


# **** Leaderboard ****
leaderboard = []

def order_leaderboard(leaderboard_list:list) -> list:
    """
    This function order a list of score, based on the following example:
    l = [("pseudo1",<scoreINT>),("pseudo2",<scoreINT>),("pseudo1",<scoreINT>)]

    This function orders the list by decreasing score, the weakest at the end

    :param leaderboard_list:
    :return: leaderboard_list_ordered
    """
    leaderboard_list_copy = []
    for i in range(len(leaderboard_list)):
        leaderboard_list_copy.append([leaderboard_list[i][0], leaderboard_list[i][1]])

    leaderboard_list_ordered = sorted(leaderboard_list_copy, key=lambda tup: tup[1], reverse=True)
    return leaderboard_list_ordered


def add_leaderboard_item(item:list):
    """
    Add a new entry to the leaderboard

    :param item: type List, [player_name : String, score : int]
    :return: None
    """
    if item not in leaderboard:
        leaderboard.append(item)

def update_leaderboard():
    """
    Order the leaderboard and pop the last element if it's longer than 10 entries

    :return: None
    """
    global leaderboard
    leaderboard_sorted = order_leaderboard(leaderboard)
    leaderboard = leaderboard_sorted.copy()
    if len(leaderboard) > 10:
        leaderboard.pop()

# *********************

def new_room_id():
    return ''.join(random.choices(string.ascii_uppercase, k=4))


def snapshot(room_id):
    """
    Return a global picture of the room at the moment
    :param room_id: str
    :return: Dictionary
    """
    return {
        'room': room_id,
        'players': {
            sid: {
                'pseudo': player['pseudo'],
                'step': player['step'],
                'grid': player['game'].get_grid(),
                'score': player['game'].get_score(),
                'owner': player['game'].get_credential()['player_uuid'],
                'ended': not player['game'].get_more_moves(),
                'has_won': player['game'].won(),
            }
            for sid, player in rooms[room_id].items()
        },
    }


def register_multiplayer(socketio):

    def enter_room(room_id, pseudo):
        sid = request.sid  # Connection ID juste received with the request
        join_room(room_id)

        rooms[room_id][sid] = {'pseudo': pseudo, 'game': Arcade2048(pseudo), 'step':0, 'won':False}
        sid_to_room[sid] = room_id

        # Callback to the frontend
        emit('room_joined', {'room': room_id, 'player_sid': sid})
        emit('new_player_joined', snapshot(room_id), to=room_id)

        # Define if the game start or if we are still waiting for players
        if len(rooms[room_id]) == MAX_PLAYERS:
            emit('game_start', to=room_id)
        else:
            emit('waiting', {'room': room_id})

    @socketio.on('check_room')
    def on_check_room():
        """
        Check if a room is waiting for someone
        :return: None
        """
        room_to_join = 0

        for room_id in rooms:
            if len(rooms[room_id]) < MAX_PLAYERS:
                already_started = False
                for each_player in rooms[room_id]:
                    if rooms[room_id][each_player]['game'].get_score() >0:
                        already_started = True

                if not already_started:
                    room_to_join = room_id

        if room_to_join != 0:
            emit('room_check', {'room_available':True, 'room': room_to_join})
        else:
            emit('room_check', {'room_available': False, 'room': -1})

    @socketio.on('create_room')
    def on_create_room(data):
        room_id = new_room_id()
        rooms[room_id] = {}
        enter_room(room_id, data.get('pseudo'))

    @socketio.on('join_room')
    def on_join_room(data):
        room_id = data.get('room').upper()
        if room_id not in rooms:
            emit('error_message', {'message': 'Room unavailable'})
        elif len(rooms[room_id]) >= MAX_PLAYERS:
            emit('error_message', {'message': 'Room already full'})
        else:
            enter_room(room_id, data.get('pseudo'))

    @socketio.on('move')
    def on_move(data):
        """
        Called when the player wants to make a move
        :param data: str, direction of the movement
        :return: None
        """
        room_id = sid_to_room.get(request.sid)
        if room_id is None:
            return
        game = rooms[room_id][request.sid]['game']

        # Movements available
        actions = {
            'up': game.move_up,
            'down': game.move_down,
            'left': game.move_left,
            'right': game.move_right,
        }

        # Does the movement required
        action = actions.get(data.get('direction'))
        if action is None:
            emit('error_message', {'message': 'Direction invalide'})
            return

        # Execute the movement
        action()

        # Check is there is a 2048
        rooms[room_id][request.sid]['won'] = game.won()
        has_won = True
        for player in rooms[room_id]:
            if not rooms[room_id][player]['won']:
                has_won = False

        if has_won:
            emit('room_won', to=room_id)

        # Increase the counter of movements played
        rooms[room_id][request.sid]['step']+=1

        # If the player reach the max movements it can do this turn
        if rooms[room_id][request.sid]['step'] >= MAX_MOVEMENTS_BEFORE_SWITCH:

            # Check if the room is waiting for it
            last_one_to_max_step = True
            for each_player in rooms[room_id]:
                if each_player==request.sid:
                    # if we compare this player with himself, useless
                    pass
                else:
                    # If someone hasn't finished yet, signal it
                    if rooms[room_id][each_player]['step']<MAX_MOVEMENTS_BEFORE_SWITCH:
                        last_one_to_max_step = False

            # If the room was waiting for it
            if last_one_to_max_step:

                # Store an instance of the game (initiate at None)
                previous_game_inst = None

                # Give the game instance to the next player
                for each_player in rooms[room_id]:
                    current_game_inst = rooms[room_id][each_player]['game']
                    rooms[room_id][each_player]['game'] = previous_game_inst
                    previous_game_inst = current_game_inst

                    # Reset the counter of movements
                    rooms[room_id][each_player]['step']=0

                # Don't forget the first player of the room
                first_inst = list(rooms[room_id].keys())[0]
                rooms[room_id][first_inst]['game'] = previous_game_inst

                # Resume the game for everyone
                emit('resume',to=room_id)

                emit('switch',snapshot(room_id), to=room_id)
            else:
                # If there are others players to wait for
                emit('waiting', {'room': room_id})

        emit('state', snapshot(room_id), to=room_id)

    @socketio.on('end_game')
    def on_end_game():
        """
        Sum each player's score to have total of the room
        Get names to add them to the leaderboard with the score
        :return: None
        """

        players = []
        t_score = 0
        room_id = sid_to_room.get(request.sid)

        emit('waiting',  to=room_id)

        # For player in the room, add the score and the pseudo to the list
        for p in rooms[room_id]:
            players.append(rooms[room_id][p]['pseudo'])
            t_score += rooms[room_id][p]['game'].get_score()
        players.sort()
        delimiter = ', '
        names = delimiter.join(players)
        add_leaderboard_item([names, t_score])
        update_leaderboard()

        emit('leaderboard', leaderboard, broadcast=True)

    @socketio.on('game_reset')
    def on_game_reset():
        """
        Call to reset the instance of the game and relatives
        :return: None
        """
        room_id = sid_to_room.get(request.sid)
        for p in rooms[room_id]:
            rooms[room_id][p]['game'].reset()
            rooms[room_id][p]['step']=0
            rooms[room_id][p]['won']=False


        emit('state', snapshot(room_id), to=room_id)
        emit('new_game', to=room_id)
        emit('resume', to=room_id)

    @socketio.on('initialisation')
    def on_initialisation():
        """
        Give the current leaderboard when someone come to the site
        :return: None
        """
        emit('leaderboard', leaderboard)

    @socketio.on('player_disconnect')
    def on_disconnect():
        """
        Called when a player disconnect from a game
        :return: None
        """
        # When disconnected, delete this sid from the room
        room_id = sid_to_room.pop(request.sid, None)
        if room_id is None:
            return

        # Delete this player from the room
        rooms[room_id].pop(request.sid)

        # If someone is still in the room
        if rooms[room_id]:
            emit('player_disconnected',  to=room_id)

        # If the room is empty, delete it
        else:
            del rooms[room_id]