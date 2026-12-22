<script setup>
import LocaleText from "@/components/text/localeText.vue";
import {DashboardConfigurationStore} from "@/stores/DashboardConfigurationStore.js";
const store = DashboardConfigurationStore()
</script>

<template>
	<div class="card">
		<div class="card-header">
			<h6 class="my-2 d-flex">
				<i class="bi bi-envelope-fill me-2"></i>
				<LocaleText t="Metrics Settings"></LocaleText>
			</h6>
		</div>
		<div class="card-body d-flex flex-column gap-3">
			<form @submit="(e) => e.preventDefault(e)" id="emailAccount">
				<div class="row gx-2 gy-2">
					<div class="col-12">
						<div class="form-check mb-2 form-switch">
							<input class="form-check-input" type="checkbox" role="switch"
								   v-model="store.Configuration.Server.metrics_enabled"
								   id="metrics_enabled">
							<label class="form-check-label" for="metrics_enabled">
								<LocaleText t="Enable Metrics"></LocaleText>
							</label>
						</div>
					</div>
					<div class="col-12 col-lg-4">
						<div class="form-group">
							<label for="server" class="text-muted mb-1">
								<strong><small>
									<LocaleText t="Api key"></LocaleText>
								</small></strong>
							</label>
							<input id="server" 
							       v-model="store.Configuration.Server.metrics_api_key"
							       type="text" class="form-control rounded-3">
						</div>
					</div>
				</div>
			</form>
		</div>
	</div>
</template>

<style scoped>

</style>
