<template>
	<!-- Title and subtitle-->
	<div class="p-4 text-center">
		<h1 class="md:text-2xl xl:text-4xl font-bold dark:text-white">2048 Coop</h1>

		<h3 v-if="is_initiated === false" class="md:text-xl font-bold dark:text-white">
			Entrez un pseudo et rejoignez une salle pour jouer !
		</h3>

		<h3 v-else class="xl:text-xl font-bold dark:text-white">
			Grille de {{ grid_owner.valueOf() }}
		</h3>
		<p v-if="status.valueOf() === 'down'" class="mt-2 text-gray-700">
			Impossible de lancer la partie
		</p>
	</div>

	<div
		class="flex flex-col-reverse lg:flex-row not-dark:bg-[linear-gradient(to_bottom,transparent_0%,white_15%,white_85%,transparent_100%)] dark:bg-[linear-gradient(to_bottom,transparent_0%,var(--color-gray-900)_15%,var(--color-gray-900)_85%,transparent_100%)]"
	>
		<!-- First third of the page | Leaderboard -->
		<div class="lg:w-1/3 flex flex-col dark:bg-gray-900 mb-10 max-lg:mt-10">
			<div
				class="flex justify-center sm:text-lg md:text-xl lg:text-2xl dark:text-white mt-2 xl:mt-5"
			>
				<p>Leaderboard</p>
			</div>
			<Leaderboard class="flex justify-around mt-5 mx-10" :leaderboard="current_leaderboard" />
		</div>

		<!-- Second third of the page | Game grid & menu -->
		<div class="relative lg:w-1/3" :class="{ 'max-lg:my-18': !has_joined_room.valueOf() }">
			<!-- First Panel to choose a pseudo and join a room -->
			<div
				v-if="!has_joined_room"
				class="absolute flex flex-col justify-center items-center inset-0 z-10"
			>
				<input
					type="text"
					placeholder="Pseudonyme"
					v-model="player_pseudo"
					class="rounded-xl mt-5 placeholder:text-2 px-4 py-2.5"
				/>
				<button
					:disabled="player_pseudo.length === 0"
					@click="check_room"
					type="button"
					class="inline-flex justify-center items-center mt-5 py-3 px-5 text-base font-medium text-center text-white dark:text-32768 disabled:dark:text-white rounded-lg bg-512 hover:bg-4096 focus:ring-4 dark:focus:ring-blue-900 disabled:cursor-not-allowed disabled:bg-2"
				>
					Rejoindre une partie
				</button>
			</div>

			<!-- Game grid display -->
			<div class="bg-white dark:bg-gray-900 mt-5">
				<div
					class="mt-1 xl:mt-4"
					:class="{
						'opacity-20 z-0':
							is_paused.valueOf() ||
							(game_won.valueOf() && !game_continue_after_won.valueOf()) ||
							game_lose.valueOf() ||
							!has_joined_room ||
							status.valueOf() === 'waiting' ||
							status.valueOf() === 'player has disconnected',
					}"
				>
					<Transition
						mode="out-in"
						enter-active-class="transition-opacity duration-500 ease-out"
						enter-from-class="opacity-0"
						enter-to-class="opacity-100"
						leave-active-class="transition-opacity duration-500 ease-in"
						leave-from-class="opacity-100"
						leave-to-class="opacity-0"
					>
						<div :key="grid_owner">
							<GameGrid v-if="is_initiated.valueOf()" :grid="game_grid" />
						</div>
					</Transition>
				</div>
			</div>

			<!-- Pause section, appears when the player pause the game by clicking on <Escape> -->
			<div
				v-if="is_paused.valueOf()"
				class="absolute flex flex-col justify-center items-center inset-0"
			>
				<button
					type="button"
					@click="game_resume"
					class="bg-1024 text-white rounded-xl text-md px-4 py-2.5 hover:cursor-pointer hover:bg-4096"
				>
					Reprendre
				</button>
				<button
					type="button"
					@click="quit_room"
					class="bg-1024 text-white rounded-xl text-md px-4 py-2.5 mt-2 hover:cursor-pointer hover:bg-4096"
				>
					Quitter
				</button>
			</div>

			<!-- Won section, appears when the player win the game -->
			<div
				v-if="game_won.valueOf() && !game_continue_after_won.valueOf()"
				class="absolute flex flex-col justify-center items-center text-center inset-0 -mt-4"
			>
				<p class="sm:text-lg md:text-xl lg:text-3xl dark:text-white font-bold">Félicitations !</p>
				<button
					type="button"
					@click="game_continue"
					class="bg-1024 text-white rounded-xl text-md px-4 py-2.5 mt-3 hover:cursor-pointer hover:bg-4096"
				>
					Continuer à jouer
				</button>
				<button
					type="button"
					@click="game_reset"
					class="bg-1024 text-white rounded-xl text-md px-4 py-2.5 mt-3 hover:cursor-pointer hover:bg-4096"
				>
					Relancer
				</button>
			</div>

			<!-- Lose section, appears when the player lose the game -->
			<div
				v-if="game_lose.valueOf()"
				class="absolute flex flex-col justify-center items-center text-center inset-0 -mt-4"
			>
				<p class="sm:text-lg md:text-xl lg:text-3xl dark:text-white font-bold">
					Dommage, vous avez perdu...
				</p>

				<button
					v-if="status !== 'player has disconnected'"
					type="button"
					@click="game_reset"
					class="bg-1024 text-white rounded-xl text-md px-4 py-2.5 mt-3 hover:cursor-pointer hover:bg-4096"
				>
					Relancer
				</button>
				<button
					type="button"
					@click="quit_room"
					class="border-1024 border text-1024 rounded-xl text-md px-4 py-2.5 mt-3 hover:cursor-pointer hover:bg-4096 hover:text-white"
				>
					Quitter
				</button>
			</div>

			<!-- When a partner disconnect -->
			<div
				v-if="
					status.valueOf() === 'player has disconnected' &&
					!game_lose.valueOf() &&
					is_initiated.valueOf()
				"
				class="absolute flex flex-col justify-center items-center text-center inset-0 -mt-4"
			>
				<p class="sm:text-lg md:text-xl lg:text-3xl dark:text-white font-bold">
					Un·e partenaire est parti·e
				</p>

				<button
					type="button"
					@click="quit_room"
					class="bg-1024 text-white rounded-xl text-md px-4 py-2.5 mt-3 hover:cursor-pointer hover:bg-4096"
				>
					Quitter
				</button>
			</div>
		</div>

		<!-- Third third of the page | Score & movements left-->
		<div
			v-if="is_initiated"
			class="flex flex-row max-lg:justify-around lg:flex-col lg:items-center text-black bg-white dark:bg-gray-900 dark:text-white lg:w-1/3 xl:mt-5"
		>
			<!-- Score -->
			<div class="flex flex-row gap-10 ml-5">
				<!-- Own score-->
				<div class="flex flex-col text-center">
					<span class="sm:text-lg md:text-xl lg:text-2xl">Score</span>
					<span class="sm:text-lg md:text-xl lg:text-xl xl:text-3xl xl:mt-3">{{ game_score }}</span>
				</div>

				<!-- Cumulated score -->
				<div class="flex flex-col text-center">
					<span class="sm:text-lg md:text-xl lg:text-2xl">Score cumulé</span>
					<span class="sm:text-lg md:text-xl lg:text-xl xl:text-3xl xl:mt-3">{{
						total_game_score
					}}</span>
				</div>
			</div>

			<div class="flex flex-row lg:mt-10 gap-10">
				<!-- Player's info -->
				<div class="flex flex-col text-center">
					<span class="sm:text-lg md:text-xl lg:text-2xl">Joueurs</span>
					<template v-for="player in players_info['names']" :key="player">
						<p v-if="player.length > 25">
							{{ player.slice(0, 22) + '...' }}
						</p>
						<p v-else>
							{{ player }}
						</p>
					</template>
				</div>

				<!-- Moves info -->
				<div class="flex flex-col text-center">
					<span class="sm:text-lg md:text-xl lg:text-2xl">Avant rotation</span>
					<p v-for="move in players_info['moves']">{{ move }}</p>
				</div>
			</div>
		</div>
	</div>

	<BackgroundEffect amount-decoration="50" duration="10" />
</template>

<script setup>
	import { onMounted, onUnmounted, ref } from 'vue';
	import { socket } from '@/services/socket';
	import GameGrid from '@/components/GameGrid.vue';
	import BackgroundEffect from '@/components/BackgroundEffect.vue';
	import Leaderboard from '@/components/Leaderboard.vue';
	import { onBeforeRouteLeave } from 'vue-router';

	const status = ref('down');
	const is_initiated = ref(false);
	const is_paused = ref(false);
	const has_joined_room = ref(false);
	const error = ref('');

	const room = ref(null);
	const player_sid = ref('');

	const game_grid = ref([
		[1024, 0, 0, 2048],
		[0, 1024, 2048, 0],
		[0, 2048, 1024, 0],
		[2048, 0, 0, 1024],
	]);
	const game_won = ref(false);
	const game_lose = ref(false);
	const game_score = ref(0);
	const total_game_score = ref(0);
	const game_continue_after_won = ref(false);
	const current_leaderboard = ref([]);

	const player_pseudo = ref('');
	const players_info = ref({});
	const grid_owner = ref('');

	function check_room() {
		// Check if a room is available (waiting for a player)
		socket.emit('check_room');
	}

	function join_or_create_room(data) {
		if (data.room_available) {
			// Send the event 'join_room' to the backend
			socket.emit('join_room', { pseudo: player_pseudo.value, room: data.room });
		} else {
			// Create a room
			socket.emit('create_room', { pseudo: player_pseudo.value });
		}
	}

	function quit_room() {
		is_initiated.value = false;
		status.value = 'initial';
		game_lose.value = false;
		game_grid.value = [
			[1024, 0, 0, 2048],
			[0, 1024, 2048, 0],
			[0, 2048, 1024, 0],
			[2048, 0, 0, 1024],
		];
		has_joined_room.value = false;

		socket.emit('player_disconnect');
	}

	function game_reset() {
		if (game_won.value) {
			socket.emit('end_game');
		}

		socket.emit('game_reset');
	}

	function game_resume() {
		is_paused.value = false;
	}

	function game_continue() {
		game_continue_after_won.value = true;
	}

	function end_of_movement(data) {
		game_grid.value = data.players[player_sid.value].grid;
		game_score.value = data.players[player_sid.value].score;

		let t_score = 0;
		let p_names = [];
		let p_moves = [];
		for (const player in data.players) {
			p_names[p_names.length] = data.players[player].pseudo;
			p_moves[p_names.length] = 10 - data.players[player].step;
			t_score += data.players[player].score;
			if (data.players[player].ended) {
				game_lose.value = true;
				socket.emit('end_game');
			}
		}
		players_info.value['names'] = p_names;
		players_info.value['moves'] = p_moves;
		total_game_score.value = t_score;
	}

	function onKeydown(event) {
		const keys = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right' };

		if (is_paused.value) {
			if (event.key !== 'Escape') {
				return;
			}
		}

		if (status.value === 'playing' && keys[event.key]) {
			event.preventDefault();
			socket.emit('move', { direction: keys[event.key] });
		}

		if (event.key === 'Escape') {
			is_paused.value = !is_paused.value;
		}
	}

	onMounted(() => {
		// When events sent by the backend are catch
		socket.on('room_check', (data) => join_or_create_room(data));
		socket.on('room_joined', (data) => {
			room.value = data.room;
			player_sid.value = data.player_sid;
			has_joined_room.value = true;
			grid_owner.value = player_pseudo.value;
			is_initiated.value = true;
		});
		socket.on('waiting', () => (status.value = 'waiting'));
		socket.on('new_player_joined', (data) => {
			let p_names = [];
			let p_moves = [];
			for (const player in data.players) {
				p_names[p_names.length] = data.players[player].pseudo;
				p_moves[p_names.length] = 10;
			}
			players_info.value['names'] = p_names;
			players_info.value['moves'] = p_moves;
		});
		socket.on('game_start', () => {
			status.value = 'playing';
		});
		socket.on('resume', () => (status.value = 'playing'));
		socket.on('state', (data) => end_of_movement(data));
		socket.on('switch', (data) => (grid_owner.value = data.players[player_sid.value].owner));
		socket.on('leaderboard', (data) => (current_leaderboard.value = data));
		socket.on('new_game', () => {
			is_paused.value = false;
			game_won.value = false;
			game_lose.value = false;
			game_continue_after_won.value = false;
		});
		socket.on('player_disconnected', () => {
			status.value = 'player has disconnected';
		});
		socket.on('error_message', (data) => (error.value = data.message));
		socket.on('room_won', () => (game_won.value = true));
		socket.connect();
		socket.emit('initialisation');
		status.value = 'initial';
		window.addEventListener('keydown', onKeydown);
	});

	onBeforeRouteLeave(() => {
		if (has_joined_room.value) {
			socket.emit('player_disconnect');
		}
	});

	onUnmounted(() => {
		window.removeEventListener('keydown', onKeydown);
		socket.off();
		socket.disconnect();
	});
</script>
