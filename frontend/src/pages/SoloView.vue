<template class="pb-100">
	<div class="p-4 text-center">
		<h1 class="md:text-2xl xl:text-4xl font-bold dark:text-white">2048 Solo</h1>
		<h3 v-if="is_initiated === false" class="md:text-xl font-bold dark:text-white">
			Faites un mouvement pour commencer !
		</h3>
		<h3 v-else class="xl:text-xl font-bold dark:text-white">
			Le jeu peut se mettre en pause avec Echap
		</h3>
		<p v-if="backend_status.valueOf() === 'down'" class="mt-2 text-gray-700">
			Impossible de lancer la partie
		</p>
	</div>

	<div
		class="flex flex-col-reverse lg:flex-row not-dark:bg-[linear-gradient(to_bottom,transparent_0%,white_15%,white_85%,transparent_100%)] dark:bg-[linear-gradient(to_bottom,transparent_0%,var(--color-gray-900)_15%,var(--color-gray-900)_85%,transparent_100%)]"
	>
		<div class="lg:w-1/3 flex flex-col">
			<div
				class="flex justify-center sm:text-lg md:text-xl lg:text-2xl dark:text-white mt-2 xl:mt-5"
			>
				<p>Leaderboard</p>
			</div>
			<Leaderboard class="flex justify-around mt-5 mx-10" :leaderboard="current_leaderboard" />
		</div>

		<div class="relative lg:w-1/3">
			<div class="bg-white dark:bg-gray-900">
				<div
					class="mt-1 xl:mt-4"
					:class="{
						'opacity-20':
							is_paused.valueOf() ||
							(game_won.valueOf() && !game_continue_after_won.valueOf()) ||
							game_lose.valueOf(),
					}"
				>
					<GameGrid v-if="backend_status.valueOf() === 'Solo ready'" :grid="game_grid" />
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
					@click="game_reset"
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

				<input
					type="text"
					placeholder="Pseudonyme"
					v-model="player_pseudo"
					class="rounded-xl mt-5 opacity-90 placeholder:text-2"
				/>
				<button
					type="button"
					@click="save_score"
					class="bg-1024 text-white rounded-xl text-md px-4 py-2.5 mt-3 hover:cursor-pointer hover:bg-4096"
				>
					Enregistrer le score
				</button>

				<button
					type="button"
					@click="game_reset"
					class="bg-1024 text-white rounded-xl text-md px-4 py-2.5 mt-3 hover:cursor-pointer hover:bg-4096"
				>
					Relancer
				</button>
			</div>
		</div>

		<div class="flex flex-col items-center text-black dark:text-white lg:w-1/3 xl:mt-5">
			<span class="sm:text-lg md:text-xl lg:text-2xl">Score</span>
			<span class="sm:text-lg md:text-xl lg:text-2xl xl:text-3xl xl:mt-5">{{ game_score }}</span>
		</div>
	</div>

	<BackgroundEffect amount-decoration="50" duration="10" />
</template>

<script setup>
	import { onMounted, onUnmounted, ref } from 'vue';
	import GameGrid from '@/components/GameGrid.vue';
	import BackgroundEffect from '@/components/BackgroundEffect.vue';
	import Leaderboard from '@/components/Leaderboard.vue';

	const message = ref('Chargement...');
	const backend_status = ref('down');
	const is_initiated = ref(false);
	const is_paused = ref(false);
	const move_response = ref(false);
	const game_grid = ref([
		[0, 0, 0, 0],
		[0, 2048, 2048, 0],
		[0, 2048, 2048, 0],
		[0, 0, 0, 0],
	]);
	const game_won = ref(false);
	const game_lose = ref(false);
	const game_score = ref(0);
	const game_continue_after_won = ref(false);
	const current_leaderboard = ref([]);

	const player_pseudo = ref('');

	const player_uuid = ref('');

	// API /api/solo/init_game
	async function init_game() {
		try {
			const response = await fetch('/api/solo/init');
			const data = await response.json();
			if (data.message === 'success') {
				is_initiated.value = true;
				player_uuid.value = data.player_uuid;
			}

			return data;
		} catch (error) {
			message.value = 'Erreur de connexion au backend';
		}
	}

	function update_grid(grid) {
		try {
			// Update all tiles based on the grid returned
			game_grid.value = grid;
		} catch (error) {
			message.value = 'Update error';
		}
	}

	function update_score(score) {
		try {
			// Update all tiles based on the grid returned
			game_score.value = score;
		} catch (error) {
			message.value = 'Update error';
		}
	}

	// API /api/solo/init
	// API /api/solo/move
	async function move_api_request(dir) {
		// If the game is not initialized yet
		if (!is_initiated.value) {
			return await init_game();
		}
		// -------------
		// If the game has started
		try {
			const player_uuid_value = player_uuid.value;

			if (!player_uuid_value) {
				message.value = 'Missing game instance ID';
				return;
			}

			const response = await fetch(`/api/solo/${encodeURIComponent(player_uuid_value)}/move`, {
				method: 'POST',
				headers: {
					Accept: 'application/json',
					'Content-Type': 'application/json',
				},
				body: JSON.stringify({ direction: dir }),
			});
			const data = await response.json();

			// i.e. data={'has_moved': true, 'game_ended':false, 'has_won':true}
			if (data.game_ended || data.has_won) {
				game_new_state(data.game_ended, data.has_won);
			}

			return data;
		} catch (error) {
			message.value = 'Erreur du move up';
		}
	}

	function game_pause() {
		is_paused.value = true;
	}

	function game_resume() {
		is_paused.value = false;
	}

	function game_continue() {
		game_continue_after_won.value = true;
		game_resume();
	}

	// API /api/solo/save_score
	async function save_score() {
		const player_uuid_value = player_uuid.value;

		if (player_pseudo.value.length > 0) {
			try {
				const response = await fetch(`/api/solo/save_score`, {
					method: 'POST',
					headers: {
						Accept: 'application/json',
						'Content-Type': 'application/json',
					},
					body: JSON.stringify({ pseudo: player_pseudo.value, score: game_score.value }),
				});
				const data = await response.json();
				if (data.success) {
					await update_leaderboard();
				} else {
					console.log('Erreur lors de la mise à jour');
				}
			} catch (error) {
				message.value = 'Erreur du move up';
			}
		}
	}

	// API /api/solo/leaderboard
	async function update_leaderboard() {
		const response = await fetch('/api/solo/leaderboard');
		current_leaderboard.value = await response.json();
		console.log('new leaderboard: ', current_leaderboard.value);
	}

	// API /api/solo/game_reset
	async function game_reset() {
		try {
			const player_uuid_value = player_uuid.value;

			const response = await fetch(`/api/solo/${encodeURIComponent(player_uuid_value)}/game_reset`);
			const data = await response.json();

			if (data.is_reset === true) {
				update_grid(data.grid);
				update_score(data.score);
				is_paused.value = false;
				game_won.value = false;
				game_lose.value = false;
				game_continue_after_won.value = false;
				game_resume();
			}
		} catch (error) {
			message.value = 'Error';
		}
	}

	function game_new_state(game_end, has_won) {
		// If the player just won, needs to be stored
		if (!game_won.value && has_won) {
			game_won.value = true;
			removeEventListener('keydown', handleKeyDown);
		} else if (game_end) {
			game_lose.value = true;
			removeEventListener('keydown', handleKeyDown);
		}
	}

	const handleKeyDown = async (event) => {
		// Keep keys from doing there initial jobs to not scroll and use their input
		if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(event.key)) {
			event.preventDefault();
		}
		let response;
		let result_data;

		if (is_paused.value) {
			if (event.key !== 'Escape') {
				return;
			}
		}

		switch (event.key) {
			// --------------
			//     Moves
			// --------------
			case 'ArrowUp':
				response = await move_api_request('up');
				result_data = await response;
				update_grid(result_data.grid);
				update_score(result_data.score);
				break;

			case 'ArrowDown':
				response = await move_api_request('down');
				result_data = await response;
				update_grid(result_data.grid);
				update_score(result_data.score);
				break;

			case 'ArrowLeft':
				response = await move_api_request('left');
				result_data = await response;
				update_grid(result_data.grid);
				update_score(result_data.score);
				break;

			case 'ArrowRight':
				response = await move_api_request('right');
				result_data = await response;
				update_grid(result_data.grid);
				update_score(result_data.score);
				break;

			// --------------
			//     Others
			// --------------
			case 'Escape':
				if (is_paused.value) {
					game_resume();
				} else {
					game_pause();
				}
				break;
		}
	};

	async function deleteInst() {
		try {
			const player_uuid_value = player_uuid.value;
			if (!player_uuid_value) {
				message.value = 'Missing player UUID';
				return;
			}

			const response = await fetch(
				`/api/solo/${encodeURIComponent(player_uuid_value)}/delete_instance`,
			);
			if (!response.ok) {
				throw new Error(`HTTP error ${response.status}`);
			}
		} catch (error) {
			message.value = 'Instance deletion error';
		}
	}

	function getOrCreateTabInstanceId() {
		const key = 'game_2048_instance_id';
		let id = sessionStorage.getItem(key);

		if (!id) {
			id = crypto.randomUUID();
			sessionStorage.setItem(key, id);
		}

		return id;
	}

	// API /api/solo/ready
	onMounted(async () => {
		// Check the connexion to the backend
		try {
			const response = await fetch('/api/solo/ready');
			const data = await response.json();
			backend_status.value = data.message;
			current_leaderboard.value = data.leaderboard;
		} catch (error) {
			message.value = 'Erreur de connexion au backend';
		}

		// If it fails, return to not go further
		if (message.value === 'Erreur de connexion au backend') {
			return;
		}

		getOrCreateTabInstanceId();

		// Event listener
		window.addEventListener('keydown', handleKeyDown);
		window.addEventListener('beforeunload', deleteInst);
	});

	onUnmounted(async () => {
		window.removeEventListener('keydown', handleKeyDown);
		window.removeEventListener('beforeunload', deleteInst);
	});
</script>
