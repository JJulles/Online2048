import uuid

from flask import Flask, jsonify, request, Response
from flask_cors import CORS
from flask_socketio import SocketIO
from flasgger import Swagger, swag_from

from main import Arcade2048
from multiplayer import register_multiplayer


# instantiate the app
app = Flask(__name__)
app.config.from_object(__name__)

swagger = Swagger(app)

# enable CORS
CORS(app, resources={r'/*': {'origins': '*'}})

socketio = SocketIO(app, cors_allowed_origins="*", logger=True, engineio_logger=True)
register_multiplayer(socketio)

# **** Game list ****
games_list = {}
map_game_instance_id = {}

def add_game_map(game_instance:Arcade2048, game_uuid:str) -> bool:
    """
    Function to not directly manipulate the game list
    Add a game to the list of current games launched

    :param game_uuid:
    :param game_instance:
    :return: None
    """
    assert game_instance is not None, "The `game_instance` arg is not defined"
    assert game_uuid is not None, "The `game_id` arg is not defined"

    if game_uuid not in games_list.keys():
        map_game_instance_id[str(game_uuid)] = game_instance
        return True
    else:
        return False

def add_game_list(game_uuid:str, player_ref:str) -> bool:
    """
    Function to not directly manipulate the game list
    Add a game to the list of current games launched

    example:
    {`player_ref` '6e4c2f0f-3a2a-4c7d-8d93-32c5146fc769' : `game_id` '1e954ac7-ae81-4ad6-9cbf-d0122f614511'}

    :param player_ref:
    :param game_uuid:
    :return: None
    """
    if player_ref not in games_list.values():
        games_list[player_ref] = game_uuid
        return True
    else:
        return False

def del_game_map(game_uuid:str) -> bool:
    """
    Function to delete an instance stored in the game list based on the game uuid

    :param game_uuid: str
    :return: boolean
    """
    assert len(map_game_instance_id)>0, "The `map_game_instance_id` is empty"
    assert map_game_instance_id[game_uuid] is not None, "The `game_id` arg is not defined"

    try:
        del map_game_instance_id[game_uuid]
        return True
    except KeyError as e:
        return False
# *********************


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
# sanity check route
@app.route('/ping', methods=['GET'])
def ping_pong():
    return jsonify('pong!')

@app.route('/api/solo/ready', methods=['GET'])
@swag_from('../specs_routes/spec_ready.yml')
def is_ready() -> Response:
    """
    Check if the backend can communicate and launch the game
    :return: Response, jsonify of text 'solo ready' as message
    """
    return jsonify({'message':'Solo ready','leaderboard':leaderboard})

@app.route('/api/solo/init', methods=['GET'])
@swag_from('../specs_routes/spec_init.yml')
def solo_init() -> Response:
    """
    Initialize the game by setting up a game_uuid and a player_uuid

    The player_uuid is created for the frontend, it will be required in request to play the right game instance

    :return: dict / Response, information about the game
    """
    try:
        # Create a random UUID for the player to access its game
        player_uuid = str(uuid.uuid4())

        # Create a random UUID for the game to protect its instance
        game_uuid = str(uuid.uuid4())

        game_inst = Arcade2048(player_uuid)
        game_inst.set_uuid(game_uuid)

        add_game_map(game_instance=game_inst, game_uuid=game_inst.id)
        add_game_list(game_uuid=game_inst.id, player_ref=game_inst.player_reference)

        game_credential = game_inst.get_credential()
        return jsonify({'message': 'success', 'grid':game_inst.get_grid(),'score':game_inst.get_score()}|game_credential)
    except Exception as e:
        return jsonify({'message': str(e)})

@app.route('/api/solo/<player_uuid>/delete_instance', methods=['DELETE'])
@swag_from('../specs_routes/spec_delete_instance.yml')
def solo_delete_instance(player_uuid:str) -> Response:
    """
    Delete the game instance based on the player_uuid and the game_uuid

    :param player_uuid: str, identify the player
    :return: dict / Response
    """
    current_instance_id = games_list[player_uuid]
    result = del_game_map(game_uuid=current_instance_id)
    return jsonify({'success': result})

@app.route('/api/solo/<player_uuid>/grid', methods=['GET'])
@swag_from('../specs_routes/spec_grid.yml')
def get_grid(player_uuid:str) -> list[list[int]] | Response:
    """
    Return the grid of the game instance based on the player_uuid

    :param player_uuid: str, identify the player
    :return: list[list[int]] | Response
    """
    try:
        current_instance_id = games_list[player_uuid]

        current_game_instance = map_game_instance_id[current_instance_id]
        return current_game_instance.get_grid()
    except Exception as e:
        return jsonify({'message': str(e)})

@app.route('/api/solo/<player_uuid>/score', methods=['GET'])
@swag_from('../specs_routes/spec_score.yml')
def get_score(player_uuid:str) -> Response:
    """
    Return the score of the game instance based on the player_uuid

    :param player_uuid: str, identify the player
    :return: dict / Response
    """
    current_instance_id = games_list[player_uuid]
    current_game_instance = map_game_instance_id[current_instance_id]

    score = current_game_instance.get_score()
    return jsonify({'score': score})

@app.route('/api/solo/<player_uuid>/move', methods=['POST'])
@swag_from('../specs_routes/spec_move.yml')
def solo_move(player_uuid:str) -> tuple[Response, int] | Response:
    """
    Move the game instance based on the player_uuid

    The same function for all movements, the direction is given by the body of the POST request (request.get_json())

    :param player_uuid: str, identify the player
    :return: dict/ Response, {'has_moved', 'game_ended','has_won', 'score', 'grid'}
    """
    # Get the current game instance
    current_instance_id = games_list[player_uuid]
    current_game_instance = map_game_instance_id[current_instance_id]

    # Get the direction of the move
    data = request.get_json()
    direction = data.get('direction')
    match direction:
        case 'up':
            current_game_instance.move_up()
            return jsonify(
                {'has_moved': True,
                 'game_ended': not current_game_instance.get_more_moves(),
                 'has_won': current_game_instance.won(),
                 'score': str(current_game_instance.get_score()),
                 'grid': current_game_instance.get_grid()
                 }
            )

        case 'down':
            current_game_instance.move_down()
            return jsonify(
                {'has_moved': True,
                 'game_ended': not current_game_instance.get_more_moves(),
                 'has_won': current_game_instance.won(),
                 'score': str(current_game_instance.get_score()),
                 'grid': current_game_instance.get_grid()
                 }
            )

        case 'left':
            current_game_instance.move_left()
            return jsonify(
                {'has_moved': True,
                 'game_ended': not current_game_instance.get_more_moves(),
                 'has_won': current_game_instance.won(),
                 'score': str(current_game_instance.get_score()),
                 'grid': current_game_instance.get_grid()
                 }
            )

        case 'right':
            current_game_instance.move_right()
            return jsonify(
                {'has_moved': True,
                 'game_ended': not current_game_instance.get_more_moves(),
                 'has_won': current_game_instance.won(),
                 'score': str(current_game_instance.get_score()),
                 'grid': current_game_instance.get_grid()
                 }
            )

        # Incorrect direction
        case _:
            return jsonify({'has_moved': False}), 400

@app.route('/api/solo/save_score', methods=['POST'])
@swag_from('../specs_routes/spec_save_score.yml')
def solo_save_score_update_leaderboard() -> tuple[Response, int]:
    """
    Save the score of the game instance then update the leaderboard

    :return: dict/ Response, int
    """
    try:
        data = request.get_json()

        assert type(data.get("pseudo")) == str, "Invalid pseudo type"
        assert type(int(data.get("score"))) == int, "Invalid score type"

        pseudo,score = data.get('pseudo'), int(data.get('score'))


        add_leaderboard_item([pseudo, score])
        update_leaderboard()

        return jsonify({'success': True}), 200

    except Exception as e:
        return jsonify({'success': False, 'details':str(e)}), 500

@app.route('/api/solo/leaderboard', methods=['GET'])
@swag_from('../specs_routes/spec_leaderboard.yml')
def get_leaderboard() -> list[list]:
    return leaderboard

@app.route('/api/solo/<player_uuid>/game_reset', methods=['GET'])
@swag_from('../specs_routes/spec_game_reset.yml')
def solo_game_reset(player_uuid:str) -> Response:
    """
    Open a popup to end the game or just pause the game
    
    :return: dict / Response, {'is_reset', 'grid', 'score'}
    """
    current_instance_id = games_list[player_uuid]
    game_instance = map_game_instance_id[current_instance_id]

    state, grid, score = game_instance.reset()
    return jsonify({'is_reset': state, 'grid': grid, 'score': score})

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5001, allow_unsafe_werkzeug=True)