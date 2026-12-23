// SPDX-License-Identifier: GPL-2.0
/*
 * Minimal NT36672-family Novatek touchscreen driver for Xiaomi beryllium.
 *
 * The first port intentionally contains only the I2C firmware-info handshake,
 * ten-slot protocol-B reporting, and threaded IRQ path. Firmware flashing,
 * vendor proc/debug interfaces, ESD recovery, factory MP tests and gesture
 * wake are deliberately excluded until their board/firmware contracts are
 * verified on the device.
 */

#include <linux/delay.h>
#include <linux/i2c.h>
#include <linux/input.h>
#include <linux/input/mt.h>
#include <linux/interrupt.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/pm.h>

#define NT36XXX_FW_I2C_ADDR	0x01
#define NT36XXX_EVENT_MAP_FWINFO	0x78
#define NT36XXX_FWINFO_LEN	17
#define NT36XXX_POINT_DATA_LEN	65
#define NT36XXX_MAX_TOUCHES	10
#define NT36XXX_DEFAULT_X	1080
#define NT36XXX_DEFAULT_Y	2246
#define NT36XXX_MAX_COORD	4096

struct nt36xxx_ts {
	struct i2c_client *client;
	struct input_dev *input;
	u16 max_x;
	u16 max_y;
};

static int nt36xxx_read(struct i2c_client *client, u16 addr,
			u8 *data, size_t len)
{
	struct i2c_msg msg[2];
	int ret, retry;

	if (!data || len < 2 || len > U16_MAX)
		return -EINVAL;

	msg[0].addr = addr;
	msg[0].flags = 0;
	msg[0].len = 1;
	msg[0].buf = data;

	msg[1].addr = addr;
	msg[1].flags = I2C_M_RD;
	msg[1].len = len - 1;
	msg[1].buf = data + 1;

	for (retry = 0; retry < 5; retry++) {
		ret = i2c_transfer(client->adapter, msg, ARRAY_SIZE(msg));
		if (ret == ARRAY_SIZE(msg))
			return 0;
		if (ret >= 0)
			ret = -EIO;
		if (retry != 4)
			msleep(20);
	}

	dev_err(&client->dev, "I2C read failed: %d\n", ret);
	return ret;
}

static int nt36xxx_read_fw_info(struct nt36xxx_ts *ts)
{
	u8 info[NT36XXX_FWINFO_LEN] = { NT36XXX_EVENT_MAP_FWINFO };
	u16 x, y;
	int ret;

	ret = nt36xxx_read(ts->client, NT36XXX_FW_I2C_ADDR,
			   info, sizeof(info));
	if (ret)
		return ret;

	/* Novatek firmware-info bytes 1 and 2 are value and complement. */
	if ((u8)(info[1] + info[2]) != 0xff) {
		dev_warn(&ts->client->dev,
			 "firmware info checksum invalid; using beryllium defaults\n");
		ts->max_x = NT36XXX_DEFAULT_X;
		ts->max_y = NT36XXX_DEFAULT_Y;
		return 0;
	}

	x = ((u16)info[5] << 8) | info[6];
	y = ((u16)info[7] << 8) | info[8];
	if (!x || !y || x > NT36XXX_MAX_COORD || y > NT36XXX_MAX_COORD) {
		dev_warn(&ts->client->dev,
			 "invalid firmware resolution %ux%u; using beryllium defaults\n",
			 x, y);
		ts->max_x = NT36XXX_DEFAULT_X;
		ts->max_y = NT36XXX_DEFAULT_Y;
		return 0;
	}

	ts->max_x = x;
	ts->max_y = y;
	dev_info(&ts->client->dev, "firmware %02x, resolution %ux%u\n",
		 info[1], ts->max_x, ts->max_y);
	return 0;
}

static irqreturn_t nt36xxx_irq_thread(int irq, void *data)
{
	struct nt36xxx_ts *ts = data;
	u8 point_data[NT36XXX_POINT_DATA_LEN + 1] = { 0 };
	bool active[NT36XXX_MAX_TOUCHES] = { false };
	unsigned int fingers = 0;
	unsigned int i;
	int ret;

	ret = nt36xxx_read(ts->client, NT36XXX_FW_I2C_ADDR,
			   point_data, sizeof(point_data));
	if (ret)
		return IRQ_HANDLED;

	for (i = 0; i < NT36XXX_MAX_TOUCHES; i++) {
		unsigned int pos = 1 + 6 * i;
		unsigned int id = point_data[pos] >> 3;
		unsigned int state = point_data[pos] & 0x07;
		unsigned int x, y, pressure, width;

		if (!id || id > NT36XXX_MAX_TOUCHES)
			continue;
		if (state != 0x01 && state != 0x02)
			continue;

		x = ((unsigned int)point_data[pos + 1] << 4) |
		    (point_data[pos + 3] >> 4);
		y = ((unsigned int)point_data[pos + 2] << 4) |
		    (point_data[pos + 3] & 0x0f);
		if (x >= ts->max_x || y >= ts->max_y)
			continue;

		width = max_t(unsigned int, point_data[pos + 4], 1);
		pressure = max_t(unsigned int, point_data[pos + 5], 1);

		active[id - 1] = true;
		input_mt_slot(ts->input, id - 1);
		input_mt_report_slot_state(ts->input, MT_TOOL_FINGER, true);
		input_report_abs(ts->input, ABS_MT_POSITION_X, x);
		input_report_abs(ts->input, ABS_MT_POSITION_Y, y);
		input_report_abs(ts->input, ABS_MT_TOUCH_MAJOR, width);
		input_report_abs(ts->input, ABS_MT_PRESSURE, pressure);
		fingers++;
	}

	for (i = 0; i < NT36XXX_MAX_TOUCHES; i++) {
		if (active[i])
			continue;
		input_mt_slot(ts->input, i);
		input_mt_report_slot_state(ts->input, MT_TOOL_FINGER, false);
	}

	input_report_key(ts->input, BTN_TOUCH, fingers != 0);
	input_mt_sync_frame(ts->input);
	input_sync(ts->input);

	return IRQ_HANDLED;
}

static int nt36xxx_probe(struct i2c_client *client)
{
	struct nt36xxx_ts *ts;
	int ret;

	if (!client->irq)
		return dev_err_probe(&client->dev, -EINVAL,
				     "missing touchscreen interrupt\n");

	if (!i2c_check_functionality(client->adapter, I2C_FUNC_I2C))
		return dev_err_probe(&client->dev, -EOPNOTSUPP,
				     "adapter lacks raw I2C transfers\n");

	ts = devm_kzalloc(&client->dev, sizeof(*ts), GFP_KERNEL);
	if (!ts)
		return -ENOMEM;

	ts->client = client;
	i2c_set_clientdata(client, ts);

	ret = nt36xxx_read_fw_info(ts);
	if (ret)
		return dev_err_probe(&client->dev, ret,
				     "failed to read Novatek firmware info\n");

	ts->input = devm_input_allocate_device(&client->dev);
	if (!ts->input)
		return -ENOMEM;

	ts->input->name = "NVTCapacitiveTouchScreen";
	ts->input->phys = "i2c/nt36xxx";
	ts->input->id.bustype = BUS_I2C;
	input_set_capability(ts->input, EV_KEY, BTN_TOUCH);
	input_set_abs_params(ts->input, ABS_MT_POSITION_X, 0,
			     ts->max_x - 1, 0, 0);
	input_set_abs_params(ts->input, ABS_MT_POSITION_Y, 0,
			     ts->max_y - 1, 0, 0);
	input_set_abs_params(ts->input, ABS_MT_TOUCH_MAJOR, 0, 255, 0, 0);
	input_set_abs_params(ts->input, ABS_MT_PRESSURE, 0, 255, 0, 0);

	ret = input_mt_init_slots(ts->input, NT36XXX_MAX_TOUCHES,
				  INPUT_MT_DIRECT | INPUT_MT_DROP_UNUSED);
	if (ret)
		return dev_err_probe(&client->dev, ret,
				     "failed to initialize multitouch slots\n");

	ret = devm_request_threaded_irq(&client->dev, client->irq, NULL,
					nt36xxx_irq_thread, IRQF_ONESHOT,
					dev_name(&client->dev), ts);
	if (ret)
		return dev_err_probe(&client->dev, ret,
				     "failed to request touchscreen IRQ\n");

	ret = input_register_device(ts->input);
	if (ret)
		return dev_err_probe(&client->dev, ret,
				     "failed to register input device\n");

	dev_info(&client->dev, "NT36672-family basic input path registered\n");
	return 0;
}

static const struct of_device_id nt36xxx_of_match[] = {
	{ .compatible = "novatek,nt36672" },
	{ }
};
MODULE_DEVICE_TABLE(of, nt36xxx_of_match);

static const struct i2c_device_id nt36xxx_i2c_ids[] = {
	{ "nt36672", 0 },
	{ }
};
MODULE_DEVICE_TABLE(i2c, nt36xxx_i2c_ids);

static struct i2c_driver nt36xxx_driver = {
	.driver = {
		.name = "novatek-nt36xxx",
		.of_match_table = nt36xxx_of_match,
	},
	.probe = nt36xxx_probe,
	.id_table = nt36xxx_i2c_ids,
};
module_i2c_driver(nt36xxx_driver);

MODULE_DESCRIPTION("Novatek NT36672-family touchscreen (basic input port)");
MODULE_AUTHOR("SynThink contributors");
MODULE_LICENSE("GPL");
