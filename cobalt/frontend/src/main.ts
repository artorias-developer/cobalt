//  Copyright (C) 2026 Artorias
//  Author: Artorias
//  Repository: https://github.com/artorias-developer/cobalt
//  SPDX-License-Identifier: AGPL-3.0-or-later

import { createApp } from "vue"

import { bootstrap } from "@/bootstrap"

import App from "@/App.vue"

const app = createApp(App)

bootstrap(app)
app.mount("#app")