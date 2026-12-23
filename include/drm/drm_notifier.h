/* SPDX-License-Identifier: GPL-2.0-only */
/*
 * DRM panel blank notifications for touchscreen companions.
 *
 * This replaces the downstream-only drm_notifier interface with a small
 * notifier chain owned by the upstream DRM panel core.
 */
#ifndef __DRM_NOTIFIER_H__
#define __DRM_NOTIFIER_H__

#include <linux/notifier.h>
#include <linux/types.h>

#define DRM_EARLY_EVENT_BLANK 0x01
#define DRM_EVENT_BLANK      0x02

enum {
	DRM_BLANK_UNBLANK = 0,
	DRM_BLANK_LP1,
	DRM_BLANK_LP2,
	DRM_BLANK_STANDBY,
	DRM_BLANK_SUSPEND,
	DRM_BLANK_POWERDOWN,
};

struct drm_notify_data {
	bool is_primary;
	void *data;
};

int drm_register_client(struct notifier_block *nb);
int drm_unregister_client(struct notifier_block *nb);
int drm_notifier_call_chain(unsigned long val, void *v);

/* Gesture-aware panels may retain the shared reset line across blanking. */
void drm_panel_reset_skip_enable(bool on);
bool drm_panel_reset_skip_enabled(void);

#endif /* __DRM_NOTIFIER_H__ */
