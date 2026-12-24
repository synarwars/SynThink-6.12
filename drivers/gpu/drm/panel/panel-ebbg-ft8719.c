// SPDX-License-Identifier: GPL-2.0-only
/*
 * Copyright (c) 2022 Joel Selvaraj <jo@jsfamily.in>
 * Generated with linux-mdss-dsi-panel-driver-generator from vendor device tree:
 * Copyright (c) 2013, The Linux Foundation. All rights reserved.
 */

#include <linux/delay.h>
#include <linux/gpio/consumer.h>
#include <linux/regulator/consumer.h>
#include <linux/module.h>
#include <linux/of.h>

#include <video/mipi_display.h>

#include <drm/drm_mipi_dsi.h>
#include <drm/drm_modes.h>
#include <drm/drm_panel.h>

static const char * const regulator_names[] = {
	"vddio",
	"vddpos",
	"vddneg",
};

static const unsigned long regulator_enable_loads[] = {
	62000,
	100000,
	100000
};

static const u8 ebbg_ft8719_on_cmds[] = {
	0x15, 0x01, 0x00, 0x00, 0x00, 0x00, 0x02, 0x00, 0x00, 0x29, 0x00, 0x00,
	0x00, 0x00, 0x00, 0x04, 0xff, 0x87, 0x19, 0x01, 0x15, 0x00, 0x00, 0x00,
	0x00, 0x00, 0x02, 0x00, 0x80, 0x29, 0x01, 0x00, 0x00, 0x00, 0x00, 0x03,
	0xff, 0x87, 0x19, 0x15, 0x00, 0x00, 0x00, 0x00, 0x00, 0x02, 0x00, 0xa0,
	0x29, 0x00, 0x00, 0x00, 0x00, 0x00, 0x04, 0xca, 0x0f, 0x0f, 0x0f, 0x15,
	0x00, 0x00, 0x00, 0x00, 0x00, 0x02, 0x00, 0x80, 0x29, 0x00, 0x00, 0x00,
	0x00, 0x00, 0x0d, 0xca, 0xbe, 0xb5, 0xad, 0xa6, 0xa0, 0x9b, 0x96, 0x91,
	0x8d, 0x8a, 0x87, 0x83, 0x15, 0x00, 0x00, 0x00, 0x00, 0x00, 0x02, 0x00,
	0x90, 0x29, 0x01, 0x00, 0x00, 0x00, 0x00, 0x0a, 0xca, 0xfe, 0xff, 0x66,
	0xf6, 0xff, 0x66, 0xfb, 0xff, 0x32, 0x15, 0x00, 0x00, 0x00, 0x00, 0x00,
	0x02, 0x00, 0xa0, 0x29, 0x00, 0x00, 0x00, 0x00, 0x00, 0x0d, 0xd6, 0x7a,
	0x79, 0x74, 0x8c, 0x8c, 0x92, 0x97, 0x9b, 0x97, 0x8f, 0x80, 0x77, 0x15,
	0x00, 0x00, 0x00, 0x00, 0x00, 0x02, 0x00, 0xb0, 0x29, 0x00, 0x00, 0x00,
	0x00, 0x00, 0x0d, 0xd6, 0x7e, 0x7d, 0x81, 0x7a, 0x7a, 0x7b, 0x7c, 0x81,
	0x84, 0x85, 0x80, 0x82, 0x15, 0x00, 0x00, 0x00, 0x00, 0x00, 0x02, 0x00,
	0xc0, 0x29, 0x00, 0x00, 0x00, 0x00, 0x00, 0x0d, 0xd6, 0x7d, 0x7d, 0x78,
	0x8a, 0x89, 0x8f, 0x97, 0x97, 0x8f, 0x8c, 0x80, 0x7a, 0x15, 0x00, 0x00,
	0x00, 0x00, 0x00, 0x02, 0x00, 0xd0, 0x29, 0x01, 0x00, 0x00, 0x00, 0x00,
	0x0d, 0xd6, 0x7e, 0x7d, 0x81, 0x7c, 0x79, 0x7b, 0x7c, 0x80, 0x84, 0x85,
	0x80, 0x82, 0x15, 0x00, 0x00, 0x00, 0x00, 0x00, 0x02, 0x00, 0xe0, 0x29,
	0x00, 0x00, 0x00, 0x00, 0x00, 0x0d, 0xd6, 0x7b, 0x7b, 0x7b, 0x80, 0x80,
	0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x15, 0x00, 0x00, 0x00, 0x00,
	0x00, 0x02, 0x00, 0xf0, 0x29, 0x00, 0x00, 0x00, 0x00, 0x00, 0x0d, 0xd6,
	0x7e, 0x7e, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80,
	0x15, 0x00, 0x00, 0x00, 0x00, 0x00, 0x02, 0x00, 0x00, 0x29, 0x00, 0x00,
	0x00, 0x00, 0x00, 0x0d, 0xd7, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80,
	0x80, 0x80, 0x80, 0x80, 0x80, 0x15, 0x00, 0x00, 0x00, 0x00, 0x00, 0x02,
	0x00, 0x10, 0x29, 0x01, 0x00, 0x00, 0x00, 0x00, 0x0d, 0xd7, 0x80, 0x80,
	0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x80, 0x15, 0x00,
	0x00, 0x00, 0x00, 0x00, 0x02, 0x00, 0x00, 0x29, 0x00, 0x00, 0x00, 0x00,
	0x00, 0x04, 0xff, 0x00, 0x00, 0x00, 0x15, 0x00, 0x00, 0x00, 0x00, 0x00,
	0x02, 0x00, 0x80, 0x29, 0x01, 0x00, 0x00, 0x00, 0x00, 0x03, 0xff, 0x00,
	0x00, 0x15, 0x00, 0x00, 0x00, 0x00, 0x00, 0x02, 0x91, 0x00, 0x15, 0x00,
	0x00, 0x00, 0x00, 0x00, 0x02, 0x51, 0xff, 0x15, 0x00, 0x00, 0x00, 0x00,
	0x00, 0x02, 0x53, 0x24, 0x15, 0x00, 0x00, 0x00, 0x00, 0x00, 0x02, 0x55,
	0x00, 0x05, 0x01, 0x00, 0x00, 0x5a, 0x00, 0x02, 0x11, 0x00, 0x05, 0x01,
	0x00, 0x00, 0x00, 0x00, 0x02, 0x29, 0x00,
};

static const u8 ebbg_ft8719_off_cmds[] = {
	0x05, 0x01, 0x00, 0x00, 0x0a, 0x00, 0x02, 0x28, 0x00, 0x05, 0x01, 0x00,
	0x00, 0x5a, 0x00, 0x02, 0x10, 0x00,
};

struct ebbg_ft8719 {
	struct drm_panel panel;
	struct mipi_dsi_device *dsi;

	struct regulator_bulk_data supplies[ARRAY_SIZE(regulator_names)];

	struct gpio_desc *reset_gpio;
};

static inline
struct ebbg_ft8719 *to_ebbg_ft8719(struct drm_panel *panel)
{
	return container_of(panel, struct ebbg_ft8719, panel);
}

static void ebbg_ft8719_reset(struct ebbg_ft8719 *ctx)
{
	gpiod_set_value_cansleep(ctx->reset_gpio, 0);
	usleep_range(4000, 5000);
	gpiod_set_value_cansleep(ctx->reset_gpio, 1);
	usleep_range(1000, 2000);
	gpiod_set_value_cansleep(ctx->reset_gpio, 0);
	usleep_range(15000, 16000);
}

static int ebbg_ft8719_send_cmds(struct ebbg_ft8719 *ctx,
				    const u8 *buf, size_t size)
{
	struct mipi_dsi_device *dsi = ctx->dsi;
	size_t offset = 0;

	while (offset < size) {
		const u8 *payload;
		size_t payload_len;
		u8 dtype, wait_ms;
		ssize_t ret;

		if (size - offset < 7)
			return -EINVAL;

		dtype = buf[offset];
		wait_ms = buf[offset + 4];
		payload_len = ((size_t)buf[offset + 5] << 8) |
			      buf[offset + 6];
		if (!payload_len || payload_len > size - offset - 7)
			return -EINVAL;

		payload = &buf[offset + 7];
		switch (dtype) {
		case 0x05: /* DCS short write, no parameter */
			ret = mipi_dsi_dcs_write(dsi, payload[0], NULL, 0);
			break;
		case 0x15: /* DCS short write, one parameter */
			if (payload_len < 2)
				return -EINVAL;
			ret = mipi_dsi_dcs_write_buffer(dsi, payload, 2);
			break;
		case 0x39: /* DCS long write */
			ret = mipi_dsi_dcs_write_buffer(dsi, payload, payload_len);
			break;
		case 0x29: /* Generic long write used by EBBG vendor register pages */
			ret = mipi_dsi_generic_write(dsi, payload, payload_len);
			break;
		default:
			dev_err(&dsi->dev, "Unsupported EBBG DSI packet type 0x%02x\n",
				dtype);
			return -EOPNOTSUPP;
		}

		if (ret < 0)
			return ret;
		if (wait_ms)
			msleep(wait_ms);

		offset += 7 + payload_len;
	}

	return 0;
}

static int ebbg_ft8719_on(struct ebbg_ft8719 *ctx)
{
	ctx->dsi->mode_flags |= MIPI_DSI_MODE_LPM;

	/* Preserve the complete vendor GCDB init sequence, including its waits. */
	return ebbg_ft8719_send_cmds(ctx, ebbg_ft8719_on_cmds,
				     sizeof(ebbg_ft8719_on_cmds));
}

static int ebbg_ft8719_off(struct ebbg_ft8719 *ctx)
{
	ctx->dsi->mode_flags &= ~MIPI_DSI_MODE_LPM;

	return ebbg_ft8719_send_cmds(ctx, ebbg_ft8719_off_cmds,
				     sizeof(ebbg_ft8719_off_cmds));
}

static int ebbg_ft8719_prepare(struct drm_panel *panel)
{
	struct ebbg_ft8719 *ctx = to_ebbg_ft8719(panel);
	struct device *dev = &ctx->dsi->dev;
	int ret;

	ret = regulator_bulk_enable(ARRAY_SIZE(ctx->supplies), ctx->supplies);
	if (ret < 0)
		return ret;

	ebbg_ft8719_reset(ctx);

	ret = ebbg_ft8719_on(ctx);
	if (ret < 0) {
		dev_err(dev, "Failed to initialize panel: %d\n", ret);
		gpiod_set_value_cansleep(ctx->reset_gpio, 1);
		regulator_bulk_disable(ARRAY_SIZE(ctx->supplies), ctx->supplies);
		return ret;
	}

	return 0;
}

static int ebbg_ft8719_unprepare(struct drm_panel *panel)
{
	struct ebbg_ft8719 *ctx = to_ebbg_ft8719(panel);
	struct device *dev = &ctx->dsi->dev;
	int ret;

	ret = ebbg_ft8719_off(ctx);
	if (ret < 0)
		dev_err(dev, "Failed to un-initialize panel: %d\n", ret);

	gpiod_set_value_cansleep(ctx->reset_gpio, 1);

	ret = regulator_bulk_disable(ARRAY_SIZE(ctx->supplies), ctx->supplies);
	if (ret)
		dev_err(panel->dev, "Failed to disable regulators: %d\n", ret);

	return 0;
}

static const struct drm_display_mode ebbg_ft8719_mode = {
	.clock = (1080 + 28 + 4 + 16) * (2246 + 120 + 4 + 12) * 60 / 1000,
	.hdisplay = 1080,
	.hsync_start = 1080 + 28,
	.hsync_end = 1080 + 28 + 4,
	.htotal = 1080 + 28 + 4 + 16,
	.vdisplay = 2246,
	.vsync_start = 2246 + 120,
	.vsync_end = 2246 + 120 + 4,
	.vtotal = 2246 + 120 + 4 + 12,
	.width_mm = 68,
	.height_mm = 141,
};

static int ebbg_ft8719_get_modes(struct drm_panel *panel,
				     struct drm_connector *connector)
{
	struct drm_display_mode *mode;

	mode = drm_mode_duplicate(connector->dev, &ebbg_ft8719_mode);
	if (!mode)
		return -ENOMEM;

	drm_mode_set_name(mode);

	mode->type = DRM_MODE_TYPE_DRIVER | DRM_MODE_TYPE_PREFERRED;
	connector->display_info.width_mm = mode->width_mm;
	connector->display_info.height_mm = mode->height_mm;
	drm_mode_probed_add(connector, mode);

	return 1;
}

static const struct drm_panel_funcs ebbg_ft8719_panel_funcs = {
	.prepare = ebbg_ft8719_prepare,
	.unprepare = ebbg_ft8719_unprepare,
	.get_modes = ebbg_ft8719_get_modes,
};

static int ebbg_ft8719_probe(struct mipi_dsi_device *dsi)
{
	struct device *dev = &dsi->dev;
	struct ebbg_ft8719 *ctx;
	int i, ret;

	ctx = devm_drm_panel_alloc(dev, struct ebbg_ft8719, panel,
				   &ebbg_ft8719_panel_funcs,
				   DRM_MODE_CONNECTOR_DSI);
	if (IS_ERR(ctx))
		return PTR_ERR(ctx);

	for (i = 0; i < ARRAY_SIZE(ctx->supplies); i++)
		ctx->supplies[i].supply = regulator_names[i];

	ret = devm_regulator_bulk_get(dev, ARRAY_SIZE(ctx->supplies),
				      ctx->supplies);
	if (ret < 0)
		return dev_err_probe(dev, ret, "Failed to get regulators\n");

	for (i = 0; i < ARRAY_SIZE(ctx->supplies); i++) {
		ret = regulator_set_load(ctx->supplies[i].consumer,
						regulator_enable_loads[i]);
		if (ret)
			return dev_err_probe(dev, ret,
						 "Failed to set regulator load\n");
	}

	ctx->reset_gpio = devm_gpiod_get(dev, "reset", GPIOD_OUT_HIGH);
	if (IS_ERR(ctx->reset_gpio))
		return dev_err_probe(dev, PTR_ERR(ctx->reset_gpio),
				     "Failed to get reset-gpios\n");

	ctx->dsi = dsi;
	mipi_dsi_set_drvdata(dsi, ctx);

	dsi->lanes = 4;
	dsi->format = MIPI_DSI_FMT_RGB888;
	dsi->mode_flags = MIPI_DSI_MODE_VIDEO | MIPI_DSI_MODE_VIDEO_BURST |
			  MIPI_DSI_MODE_VIDEO_HSE | MIPI_DSI_CLOCK_NON_CONTINUOUS;

	ctx->panel.prepare_prev_first = true;

	ret = drm_panel_of_backlight(&ctx->panel);
	if (ret)
		return dev_err_probe(dev, ret, "Failed to get backlight\n");

	drm_panel_add(&ctx->panel);

	ret = mipi_dsi_attach(dsi);
	if (ret < 0) {
		dev_err(dev, "Failed to attach to DSI host: %d\n", ret);
		drm_panel_remove(&ctx->panel);
		return ret;
	}

	return 0;
}

static void ebbg_ft8719_remove(struct mipi_dsi_device *dsi)
{
	struct ebbg_ft8719 *ctx = mipi_dsi_get_drvdata(dsi);
	int ret;

	ret = mipi_dsi_detach(dsi);
	if (ret < 0)
		dev_err(&dsi->dev, "Failed to detach from DSI host: %d\n", ret);

	drm_panel_remove(&ctx->panel);
}

static const struct of_device_id ebbg_ft8719_of_match[] = {
	{ .compatible = "ebbg,ft8719" },
	{ /* sentinel */ }
};
MODULE_DEVICE_TABLE(of, ebbg_ft8719_of_match);

static struct mipi_dsi_driver ebbg_ft8719_driver = {
	.probe = ebbg_ft8719_probe,
	.remove = ebbg_ft8719_remove,
	.driver = {
		.name = "panel-ebbg-ft8719",
		.of_match_table = ebbg_ft8719_of_match,
	},
};
module_mipi_dsi_driver(ebbg_ft8719_driver);

MODULE_AUTHOR("Joel Selvaraj <jo@jsfamily.in>");
MODULE_DESCRIPTION("DRM driver for EBBG FT8719 video dsi panel");
MODULE_LICENSE("GPL v2");
