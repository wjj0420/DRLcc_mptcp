#include <linux/build-salt.h>
#include <linux/module.h>
#include <linux/vermagic.h>
#include <linux/compiler.h>

BUILD_SALT;

MODULE_INFO(vermagic, VERMAGIC_STRING);
MODULE_INFO(name, KBUILD_MODNAME);

__visible struct module __this_module
__attribute__((section(".gnu.linkonce.this_module"))) = {
	.name = KBUILD_MODNAME,
	.init = init_module,
#ifdef CONFIG_MODULE_UNLOAD
	.exit = cleanup_module,
#endif
	.arch = MODULE_ARCH_INIT,
};

#ifdef CONFIG_RETPOLINE
MODULE_INFO(retpoline, "Y");
#endif

static const struct modversion_info ____versions[]
__used
__attribute__((section("__versions"))) = {
	{ 0x8e322069, "module_layout" },
	{ 0xac582439, "tcp_unregister_congestion_control" },
	{ 0x8cde686d, "netlink_kernel_release" },
	{ 0xd6bc88e0, "tcp_register_congestion_control" },
	{ 0x32aed92e, "__netlink_kernel_create" },
	{ 0x3e7742f6, "init_net" },
	{ 0xdb7305a1, "__stack_chk_fail" },
	{ 0x8daa5d26, "netlink_unicast" },
	{ 0x69acdf38, "memcpy" },
	{ 0x5be8bd44, "__nlmsg_put" },
	{ 0x7f834d4d, "__alloc_skb" },
	{ 0x91715312, "sprintf" },
	{ 0xd714bf3, "mptcp_static_key" },
	{ 0x7c32d0f0, "printk" },
	{ 0xbdfb6dbb, "__fentry__" },
};

static const char __module_depends[]
__used
__attribute__((section(".modinfo"))) =
"depends=";

