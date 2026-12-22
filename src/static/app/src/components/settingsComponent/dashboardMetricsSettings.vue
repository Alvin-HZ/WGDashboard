<script setup>
import LocaleText from "@/components/text/localeText.vue";
import {DashboardConfigurationStore} from "@/stores/DashboardConfigurationStore.js";
import {fetchPost} from "@/utilities/fetch.js";
import {computed, ref} from "vue";
const store = DashboardConfigurationStore()

const metricsEnabled = ref(store.Configuration.Metrics.metrics_enabled)
const metricsApiKey = ref(store.Configuration.Metrics.metrics_api_key)
const systemMetrics = ref(store.Configuration.Metrics.system_metrics)
const saving = ref(false)

const hasChanges = computed(() => {
	return metricsEnabled.value !== store.Configuration.Metrics.metrics_enabled ||
		metricsApiKey.value !== store.Configuration.Metrics.metrics_api_key ||
		systemMetrics.value !== store.Configuration.Metrics.system_metrics
})

const saveSettings = async () => {
	saving.value = true
	const updates = [
		["metrics_enabled", metricsEnabled.value],
		["metrics_api_key", metricsApiKey.value],
		["system_metrics", systemMetrics.value]
	]
	let completed = 0
	let failed = false

	await Promise.all(updates.map(([key, value]) => fetchPost("/api/updateDashboardConfigurationItem", {
		section: "Metrics",
		key: key,
		value: value
	}, (res) => {
		if (res.status){
			store.Configuration.Metrics[key] = res.data
		}else{
			failed = true
			store.newMessage("Server", res.message ?? "Metrics settings failed to save", "danger")
		}
		completed++
	})))

	saving.value = false
	if (!failed && completed === updates.length){
		store.newMessage("Server", "Metrics settings saved", "success")
	}
}

const generateApiKey = () => {
	const bytes = new Uint8Array(32)
	window.crypto.getRandomValues(bytes)
	return btoa(String.fromCharCode(...bytes))
		.replace(/\+/g, "-")
		.replace(/\//g, "_")
		.replace(/=+$/, "")
}

const generateMetricsApiKey = () => {
	metricsApiKey.value = generateApiKey()
}

</script>

<template>
	<div class="card">
		<div class="card-header">
			<h6 class="my-2 d-flex">
				<i class="bi bi-speedometer2 me-2"></i>
				<LocaleText t="Metrics Settings"></LocaleText>
			</h6>
		</div>
		<div class="card-body d-flex flex-column gap-3">
			<form @submit="(e) => {e.preventDefault(); saveSettings()}" id="metricsSettings">
				<div class="row gx-2 gy-2">
					<div class="col-12">
						<div class="form-check mb-2 form-switch">
							<input class="form-check-input" type="checkbox" role="switch"
								   v-model="metricsEnabled"
								   id="metrics_enabled">
							<label class="form-check-label" for="metrics_enabled">
								<LocaleText t="Enable Metrics"></LocaleText>
							</label>
						</div>
					</div>
					<div class="col-12 col-lg-6">
						<div class="form-group">
							<label for="metrics_api_key" class="text-muted mb-1">
								<strong><small>
									<LocaleText t="Api key"></LocaleText>
								</small></strong>
							</label>
							<div class="input-group">
								<input id="metrics_api_key"
								       v-model="metricsApiKey"
								       type="text" class="form-control rounded-start-3 font-monospace">
								<button class="btn bg-primary-subtle text-primary-emphasis border-primary-subtle rounded-end-3"
								        type="button"
								        @click="generateMetricsApiKey">
									<i class="bi bi-arrow-repeat me-2"></i>
									<LocaleText t="Generate"></LocaleText>
								</button>
							</div>
						</div>
					</div>
					<div class="col-12">
    					<label class="text-muted mb-1">
    						<strong><small>
    							<LocaleText t="Toggle individual metrics (requires restart)"></LocaleText>
    						</small></strong>
    					</label>
						<div class="form-check mb-2 form-switch">
							<input class="form-check-input" type="checkbox" role="switch"
								   v-model="systemMetrics"
								   id="system_metrics">
							<label class="form-check-label" for="system_metrics">
								<LocaleText t="Enable System Metrics"></LocaleText>
							</label>
						</div>
					</div>
					<div class="col-12">
						<button class="btn bg-primary-subtle text-primary-emphasis border-primary-subtle rounded-3"
						        type="submit"
						        :disabled="saving || !hasChanges">
							<i class="bi bi-save2-fill me-2"></i>
							<LocaleText t="Save"></LocaleText>
						</button>
					</div>
				</div>
			</form>
		</div>
	</div>
</template>

<style scoped>

</style>
