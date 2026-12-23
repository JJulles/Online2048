<template>
	<!-- Flowbite component -->
	<!-- https://flowbite-vue.com/components/footer -->
	<fwb-footer
		footer-type="logo"
		class="w-full opacity-90 backdrop-blur-sm bg-gray-50 py-2! md:py-3!"
	>
		<div class="w-full max-w-(--breakpoint-xl) mx-auto px-4 py-1">
			<div class="flex items-center justify-between">
				<fwb-footer-brand
					src="logo.svg"
					alt="2048 Online Logo"
					name="2048 Online"
					class="mb-0!"
					image-class="h-6 sm:h-8"
					name-class="text-base sm:text-xl"
				/>
				<fwb-footer-link-group
					class="flex flex-wrap items-center gap-4 sm:gap-6 text-xs sm:text-sm text-gray-500 mb-0! dark:text-gray-400"
				>
					<RouterLink to="/apidocs"> Route API </RouterLink>
				</fwb-footer-link-group>
			</div>
			<hr class="my-1.5 sm:my-2 border-gray-200 dark:border-gray-700" />

			<fwb-footer-copyright href="/" by="Jules Couture™" class="text-xs" />
		</div>
	</fwb-footer>
</template>

<script setup>
	import { FwbFooter, FwbFooterBrand, FwbFooterCopyright, FwbFooterLinkGroup } from 'flowbite-vue';
</script>
