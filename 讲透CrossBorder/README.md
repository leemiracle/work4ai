# 讲透CrossBorder — 外贸/出海/跨境电商开源工具知识库（2026-11-17）

用户提供的 110 仓精选清单（含 AccioWork 官方 3 仓；十类：agent-skill 16 / shop-platform 20 / erp 11 / sourcing 13 / payment 5 / logistics 4 / marketing 11 / content-monetize 19 / remote-work 6 / resource 5）。
产物三件套：本地仓（/usr-data/data2/repos/crossborder-projects/，命中三根目录盘点→软链，缺失→三通道降级克隆）+ DeepWiki 全量 + 状态表；重点仓另走 understand 图谱全链（见文末「understand 全链进度」）。

**终态**：DeepWiki TRUE_100 = **89** ｜ 已有产物(他组指针) = **2** ｜ NOT_INDEXED = **19** ｜ 其他 = 0
本地：软链 3 ｜ 本地已有 0 ｜ 新克隆 107（direct 71 + gh-proxy 36）｜ 待/失败 0

> 新抓产物在本组 `讲透CrossBorder/{org}_{name}/deepwiki/`；带「已有产物」指针的仓复用讲透宇宙既有单元。
> NOT_INDEXED 19 仓（awesome 清单类 + 中文小仓 + 微型仓为主）走 repo-docs 兜底（bin/repodocs.py，见 PROGRESS）。
> 勘误：本页 2026-11-23 前的头部文字系从 讲透AICompiler 模板移植时漏改（写成"编译器/算子…171 仓"），已按 repos-curated.tsv 实际口径改正。

| slug | 类别 | Star | 本地 | DeepWiki | 产物路径 |
|---|---|---|---|---|---|
| [openclaw/openclaw](https://github.com/openclaw/openclaw) | agent-skill | 394618 | 软链→/usr-data/data2/repos/agent-repos/repo/agent/awesome-agents/repos/openclaw | TRUE_100 | 讲透CrossBorder/openclaw_openclaw/deepwiki |
| [firecrawl/firecrawl](https://github.com/firecrawl/firecrawl) | sourcing | 202446 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/firecrawl_firecrawl/deepwiki |
| [harry0703/MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) | content-monetize | 144104 | 软链→/usr-data/data2/repos/ai-trending/MoneyPrinterTurbo | 已有产物(他组) | 讲透宇宙/05-侦/讲透ai-trending/MoneyPrinterTurbo/deepwiki |
| [stablyai/orca](https://github.com/stablyai/orca) | remote-work | 127155 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/stablyai_orca/deepwiki |
| [debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio) | content-monetize | 112222 | 软链→/usr-data/data2/repos/ai-trending/VoiceStudio | TRUE_100 | 讲透CrossBorder/debpalash_VoiceStudio/deepwiki |
| [D4Vinci/Scrapling](https://github.com/D4Vinci/Scrapling) | sourcing | 103766 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/D4Vinci_Scrapling/deepwiki |
| [unclecode/crawl4ai](https://github.com/unclecode/crawl4ai) | sourcing | 87464 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/unclecode_crawl4ai/deepwiki |
| [scrapy/scrapy](https://github.com/scrapy/scrapy) | sourcing | 65440 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/scrapy_scrapy/deepwiki |
| [odoo/odoo](https://github.com/odoo/odoo) | erp | 55854 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/odoo_odoo/deepwiki |
| [lukasz-madon/awesome-remote-job](https://github.com/lukasz-madon/awesome-remote-job) | remote-work | 50695 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/lukasz-madon_awesome-remote-job/deepwiki |
| [juspay/hyperswitch](https://github.com/juspay/hyperswitch) | payment | 45790 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/juspay_hyperswitch/deepwiki |
| [frappe/erpnext](https://github.com/frappe/erpnext) | erp | 41367 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/frappe_erpnext/deepwiki |
| [YunaiV/ruoyi-vue-pro](https://github.com/YunaiV/ruoyi-vue-pro) | erp | 40469 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/YunaiV_ruoyi-vue-pro/deepwiki |
| [medusajs/medusa](https://github.com/medusajs/medusa) | shop-platform | 37282 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/medusajs_medusa/deepwiki |
| [FujiwaraChoki/MoneyPrinterV2](https://github.com/FujiwaraChoki/MoneyPrinterV2) | content-monetize | 32463 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/FujiwaraChoki_MoneyPrinterV2/deepwiki |
| [bagisto/bagisto](https://github.com/bagisto/bagisto) | shop-platform | 28379 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/bagisto_bagisto/deepwiki |
| [enescingoz/awesome-n8n-templates](https://github.com/enescingoz/awesome-n8n-templates) | marketing | 26448 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/enescingoz_awesome-n8n-templates/deepwiki |
| [saleor/saleor](https://github.com/saleor/saleor) | shop-platform | 23579 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/saleor_saleor/deepwiki |
| [Evil0ctal/Douyin_TikTok_Download_API](https://github.com/Evil0ctal/Douyin_TikTok_Download_API) | content-monetize | 21452 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/Evil0ctal_Douyin_TikTok_Download_API/deepwiki |
| [EthicalML/awesome-production-machine-learning](https://github.com/EthicalML/awesome-production-machine-learning) | resource | 21111 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/EthicalML_awesome-production-machine-learning/deepwiki |
| [RunaCapital/awesome-oss-alternatives](https://github.com/RunaCapital/awesome-oss-alternatives) | resource | 19872 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/RunaCapital_awesome-oss-alternatives/deepwiki |
| [jianchang512/pyvideotrans](https://github.com/jianchang512/pyvideotrans) | content-monetize | 19766 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/jianchang512_pyvideotrans/deepwiki |
| [Huanshere/VideoLingo](https://github.com/Huanshere/VideoLingo) | content-monetize | 19289 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/Huanshere_VideoLingo/deepwiki |
| [JoeanAmier/TikTokDownloader](https://github.com/JoeanAmier/TikTokDownloader) | content-monetize | 17528 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/JoeanAmier_TikTokDownloader/deepwiki |
| [Billionmail/BillionMail](https://github.com/Billionmail/BillionMail) | marketing | 16399 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/Billionmail_BillionMail/deepwiki |
| [spree/spree](https://github.com/spree/spree) | shop-platform | 15845 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/spree_spree/deepwiki |
| [midday-ai/midday](https://github.com/midday-ai/midday) | erp | 15125 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/midday-ai_midday/deepwiki |
| [krillinai/OpenCreator](https://github.com/krillinai/OpenCreator) | content-monetize | 14397 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/krillinai_OpenCreator/deepwiki |
| [vercel/commerce](https://github.com/vercel/commerce) | shop-platform | 14308 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/vercel_commerce/deepwiki |
| [FujiwaraChoki/MoneyPrinter](https://github.com/FujiwaraChoki/MoneyPrinter) | content-monetize | 14211 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/FujiwaraChoki_MoneyPrinter/deepwiki |
| [seleniumbase/SeleniumBase](https://github.com/seleniumbase/SeleniumBase) | sourcing | 13268 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/seleniumbase_SeleniumBase/deepwiki |
| [aureuserp/aureuserp](https://github.com/aureuserp/aureuserp) | erp | 12249 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/aureuserp_aureuserp/deepwiki |
| [magento/magento2](https://github.com/magento/magento2) | shop-platform | 12240 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/magento_magento2/deepwiki |
| [code4craft/webmagic](https://github.com/code4craft/webmagic) | sourcing | 11661 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/code4craft_webmagic/deepwiki |
| [nexmoe/VidBee](https://github.com/nexmoe/VidBee) | content-monetize | 11163 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/nexmoe_VidBee/deepwiki |
| [unopim/unopim](https://github.com/unopim/unopim) | shop-platform | 11072 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/unopim_unopim/deepwiki |
| [dotnet/eShop](https://github.com/dotnet/eShop) | shop-platform | 11023 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/dotnet_eShop/deepwiki |
| [vuestorefront/vue-storefront](https://github.com/vuestorefront/vue-storefront) | shop-platform | 10964 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/vuestorefront_vue-storefront/deepwiki |
| [woocommerce/woocommerce](https://github.com/woocommerce/woocommerce) | shop-platform | 10604 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/woocommerce_woocommerce/deepwiki |
| [invoiceninja/invoiceninja](https://github.com/invoiceninja/invoiceninja) | erp | 10597 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/invoiceninja_invoiceninja/deepwiki |
| [evershopcommerce/evershop](https://github.com/evershopcommerce/evershop) | shop-platform | 10560 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/evershopcommerce_evershop/deepwiki |
| [akaunting/akaunting](https://github.com/akaunting/akaunting) | erp | 10314 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/akaunting_akaunting/deepwiki |
| [nopSolutions/nopCommerce](https://github.com/nopSolutions/nopCommerce) | shop-platform | 10186 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/nopSolutions_nopCommerce/deepwiki |
| [apify/crawlee-python](https://github.com/apify/crawlee-python) | sourcing | 9677 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/apify_crawlee-python/deepwiki |
| [PrestaShop/PrestaShop](https://github.com/PrestaShop/PrestaShop) | shop-platform | 9255 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/PrestaShop_PrestaShop/deepwiki |
| [btw-so/open-source-alternatives](https://github.com/btw-so/open-source-alternatives) | resource | 8992 | 克隆(gh-proxy) | NOT_INDEXED | 讲透CrossBorder/btw-so_open-source-alternatives/deepwiki |
| [idurar/idurar-erp-crm](https://github.com/idurar/idurar-erp-crm) | erp | 8960 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/idurar_idurar-erp-crm/deepwiki |
| [Johnserf-Seed/TikTokDownload](https://github.com/Johnserf-Seed/TikTokDownload) | content-monetize | 8899 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/Johnserf-Seed_TikTokDownload/deepwiki |
| [ever-co/ever-gauzy](https://github.com/ever-co/ever-gauzy) | erp | 8858 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/ever-co_ever-gauzy/deepwiki |
| [aimeos/aimeos-laravel](https://github.com/aimeos/aimeos-laravel) | shop-platform | 8713 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/aimeos_aimeos-laravel/deepwiki |
| [vendurehq/vendure](https://github.com/vendurehq/vendure) | shop-platform | 8600 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/vendurehq_vendure/deepwiki |
| [Sylius/Sylius](https://github.com/Sylius/Sylius) | shop-platform | 8574 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/Sylius_Sylius/deepwiki |
| [cporter202/API-mega-list](https://github.com/cporter202/API-mega-list) | resource | 8399 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/cporter202_API-mega-list/deepwiki |
| [opencart/opencart](https://github.com/opencart/opencart) | shop-platform | 8241 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/opencart_opencart/deepwiki |
| [lorien/awesome-web-scraping](https://github.com/lorien/awesome-web-scraping) | resource | 8233 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/lorien_awesome-web-scraping/deepwiki |
| [RayVentura/ShortGPT](https://github.com/RayVentura/ShortGPT) | content-monetize | 8176 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/RayVentura_ShortGPT/deepwiki |
| [alirezamika/autoscraper](https://github.com/alirezamika/autoscraper) | sourcing | 8096 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/alirezamika_autoscraper/deepwiki |
| [Dolibarr/dolibarr](https://github.com/Dolibarr/dolibarr) | erp | 7877 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/Dolibarr_dolibarr/deepwiki |
| [engineerapart/TheRemoteFreelancer](https://github.com/engineerapart/TheRemoteFreelancer) | remote-work | 7610 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/engineerapart_TheRemoteFreelancer/deepwiki |
| [ddean2009/MoneyPrinterPlus](https://github.com/ddean2009/MoneyPrinterPlus) | content-monetize | 7357 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/ddean2009_MoneyPrinterPlus/deepwiki |
| [go-rod/rod](https://github.com/go-rod/rod) | sourcing | 7159 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/go-rod_rod/deepwiki |
| [adbar/trafilatura](https://github.com/adbar/trafilatura) | sourcing | 7144 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/adbar_trafilatura/deepwiki |
| [flexprice/flexprice](https://github.com/flexprice/flexprice) | erp | 6876 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/flexprice_flexprice/deepwiki |
| [davidteather/TikTok-Api](https://github.com/davidteather/TikTok-Api) | content-monetize | 6759 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/davidteather_TikTok-Api/deepwiki |
| [django-oscar/django-oscar](https://github.com/django-oscar/django-oscar) | shop-platform | 6637 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/django-oscar_django-oscar/deepwiki |
| [t3dotgg/stripe-recommendations](https://github.com/t3dotgg/stripe-recommendations) | payment | 6467 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/t3dotgg_stripe-recommendations/deepwiki |
| [brightdata/cli](https://github.com/brightdata/cli) | sourcing | 6204 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/brightdata_cli/deepwiki |
| [YILS-LIN/short-video-factory](https://github.com/YILS-LIN/short-video-factory) | content-monetize | 6173 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/YILS-LIN_short-video-factory/deepwiki |
| [buxuku/SmartSub](https://github.com/buxuku/SmartSub) | content-monetize | 6073 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/buxuku_SmartSub/deepwiki |
| [thephpleague/omnipay](https://github.com/thephpleague/omnipay) | payment | 6067 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/thephpleague_omnipay/deepwiki |
| [ethanplusai/sellbird](https://github.com/ethanplusai/sellbird) | marketing | 5987 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/ethanplusai_sellbird/deepwiki |
| [ramjke/Translumo](https://github.com/ramjke/Translumo) | content-monetize | 5929 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/ramjke_Translumo/deepwiki |
| [liuzhao1225/YouDub-webui](https://github.com/liuzhao1225/YouDub-webui) | content-monetize | 5860 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/liuzhao1225_YouDub-webui/deepwiki |
| [gz-yami/mall4j](https://github.com/gz-yami/mall4j) | shop-platform | 5332 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/gz-yami_mall4j/deepwiki |
| [darkzOGx/youtube-automation-agent](https://github.com/darkzOGx/youtube-automation-agent) | content-monetize | 5248 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/darkzOGx_youtube-automation-agent/deepwiki |
| [fleetbase/fleetbase](https://github.com/fleetbase/fleetbase) | logistics | 4654 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/fleetbase_fleetbase/deepwiki |
| [activemerchant/active_merchant](https://github.com/activemerchant/active_merchant) | payment | 4602 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/activemerchant_active_merchant/deepwiki |
| [GreaterWMS/GreaterWMS](https://github.com/GreaterWMS/GreaterWMS) | logistics | 4458 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/GreaterWMS_GreaterWMS/deepwiki |
| [omkarcloud/google-maps-scraper](https://github.com/omkarcloud/google-maps-scraper) | sourcing | 3940 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/omkarcloud_google-maps-scraper/deepwiki |
| [eracle/OpenOutreach](https://github.com/eracle/OpenOutreach) | marketing | 3744 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/eracle_OpenOutreach/deepwiki |
| [artesaos/seotools](https://github.com/artesaos/seotools) | marketing | 3372 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/artesaos_seotools/deepwiki |
| [aaron-he-zhu/aaron-marketing-skills](https://github.com/aaron-he-zhu/aaron-marketing-skills) | agent-skill | 3153 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/aaron-he-zhu_aaron-marketing-skills/deepwiki |
| [youpi-pg/YouPI-PG](https://github.com/youpi-pg/YouPI-PG) | payment | 3075 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/youpi-pg_YouPI-PG/deepwiki |
| [Mahanaicoach/google-maps-scraper-kit](https://github.com/Mahanaicoach/google-maps-scraper-kit) | marketing | 2497 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/Mahanaicoach_google-maps-scraper-kit/deepwiki |
| [next-1688/1688-shopkeeper](https://github.com/next-1688/1688-shopkeeper) | agent-skill | 1695 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/next-1688_1688-shopkeeper/deepwiki |
| [sethblack/python-seo-analyzer](https://github.com/sethblack/python-seo-analyzer) | marketing | 1496 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/sethblack_python-seo-analyzer/deepwiki |
| [nexscope-ai/eCommerce-Skills](https://github.com/nexscope-ai/eCommerce-Skills) | agent-skill | 1445 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/nexscope-ai_eCommerce-Skills/deepwiki |
| [ALwrity/ALwrity](https://github.com/ALwrity/ALwrity) | marketing | 1225 | 克隆(gh-proxy) | NOT_INDEXED | 讲透CrossBorder/ALwrity_ALwrity/deepwiki |
| [heqiangdiao-wq/AI-Cross-Border-Ecommerce-Agent-Toolkit](https://github.com/heqiangdiao-wq/AI-Cross-Border-Ecommerce-Agent-Toolkit) | agent-skill | 1208 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/heqiangdiao-wq_AI-Cross-Border-Ecommerce-Agent-Toolkit/deepwiki |
| [serpapi/awesome-seo-tools](https://github.com/serpapi/awesome-seo-tools) | marketing | 1156 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/serpapi_awesome-seo-tools/deepwiki |
| [liangdabiao/amazon-sorftime-research-MCP-skill](https://github.com/liangdabiao/amazon-sorftime-research-MCP-skill) | agent-skill | 1141 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/liangdabiao_amazon-sorftime-research-MCP-skill/deepwiki |
| [cbovis/awesome-digital-nomads](https://github.com/cbovis/awesome-digital-nomads) | remote-work | 1081 | 克隆(gh-proxy) | TRUE_100 | 讲透CrossBorder/cbovis_awesome-digital-nomads/deepwiki |
| [nexscope-ai/Amazon-Skills](https://github.com/nexscope-ai/Amazon-Skills) | agent-skill | 874 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/nexscope-ai_Amazon-Skills/deepwiki |
| [kaizensoze/remote-freelance-jobs](https://github.com/kaizensoze/remote-freelance-jobs) | remote-work | 611 | 克隆(gh-proxy) | NOT_INDEXED | 讲透CrossBorder/kaizensoze_remote-freelance-jobs/deepwiki |
| [coopcycle/coopcycle-web](https://github.com/coopcycle/coopcycle-web) | logistics | 605 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/coopcycle_coopcycle-web/deepwiki |
| [anselleeyy/logistics-back](https://github.com/anselleeyy/logistics-back) | logistics | 575 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/anselleeyy_logistics-back/deepwiki |
| [next-1688/1688-item-select](https://github.com/next-1688/1688-item-select) | agent-skill | 567 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/next-1688_1688-item-select/deepwiki |
| [next-1688/1688-source-suppliers](https://github.com/next-1688/1688-source-suppliers) | agent-skill | 553 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/next-1688_1688-source-suppliers/deepwiki |
| [oxylabs/1688-scraper](https://github.com/oxylabs/1688-scraper) | sourcing | 549 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/oxylabs_1688-scraper/deepwiki |
| [bizspring-mall/BizSpring-Cross-Border-Mall](https://github.com/bizspring-mall/BizSpring-Cross-Border-Mall) | shop-platform | 503 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/bizspring-mall_BizSpring-Cross-Border-Mall/deepwiki |
| [georgemandis/remote-working-list](https://github.com/georgemandis/remote-working-list) | remote-work | 453 | 克隆(gh-proxy) | NOT_INDEXED | 讲透CrossBorder/georgemandis_remote-working-list/deepwiki |
| [uyoufu/UZonMail](https://github.com/uyoufu/UZonMail) | marketing | 276 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/uyoufu_UZonMail/deepwiki |
| [hikari0511/awesome-amazon-ec-skills](https://github.com/hikari0511/awesome-amazon-ec-skills) | agent-skill | 261 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/hikari0511_awesome-amazon-ec-skills/deepwiki |
| [amicalhq/refref](https://github.com/amicalhq/refref) | marketing | 247 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/amicalhq_refref/deepwiki |
| [xiongQvQ/AI_Find_Customer](https://github.com/xiongQvQ/AI_Find_Customer) | agent-skill | 211 | 克隆(gh-proxy) | NOT_INDEXED | 讲透CrossBorder/xiongQvQ_AI_Find_Customer/deepwiki |
| [superjack2050/1688-cli](https://github.com/superjack2050/1688-cli) | agent-skill | 150 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/superjack2050_1688-cli/deepwiki |
| [fleixweb/superleads](https://github.com/fleixweb/superleads) | agent-skill | 56 | 克隆(direct) | TRUE_100 | 讲透CrossBorder/fleixweb_superleads/deepwiki |
| [AccioWork/agent-skills](https://github.com/AccioWork/agent-skills) | agent-skill | 13 | 克隆(direct) | 已有产物(他组) | 讲透宇宙/05-侦/讲透ai-trending/agent-skills/deepwiki |
| [AccioWork/shipping-cost-estimator](https://github.com/AccioWork/shipping-cost-estimator) | agent-skill | 3 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/AccioWork_shipping-cost-estimator/deepwiki |
| [AccioWork/hs-code-lookup](https://github.com/AccioWork/hs-code-lookup) | agent-skill | 3 | 克隆(direct) | NOT_INDEXED | 讲透CrossBorder/AccioWork_hs-code-lookup/deepwiki |

## understand 全链进度（重点仓，2026-11-17 追加令；2026-11-23 盘上对账）

| 仓 | 状态 | 图谱 | 产物 |
|---|---|---|---|
| [unclecode/crawl4ai](https://github.com/unclecode/crawl4ai) | ✅ 他线全链（2026-11-20，understand-uccl 线） | 见单元 README | `讲透宇宙/02-透/讲透crawl4ai/`（onboarding + explain 13 篇 + CAPABILITY） |
| [firecrawl/firecrawl](https://github.com/firecrawl/firecrawl) | ✅ 他线全链（2026-11-21，understand 队列线） | 仓内 `.understand-anything/knowledge-graph.json`（11-21 06:46） | `讲透宇宙/05-侦/讲透Understand队列/firecrawl/`（onboarding + explain 12 篇 + CAPABILITY） |
| [harry0703/MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) | ✅ 已有全链（2026-11-13） | 264n/562e/14 层/14 步 @ed1dc678 | `讲透宇宙/02-透/讲透MoneyPrinterTurbo/`（README + ONBOARDING + explain 6 篇） |
| [scrapy/scrapy](https://github.com/scrapy/scrapy) | ⏳ 已 prepare（0 批） | — | 仓内 `.understand-anything/intermediate/` |
| [juspay/hyperswitch](https://github.com/juspay/hyperswitch) | ⏳ 待 prepare | — | — |
| [medusajs/medusa](https://github.com/medusajs/medusa) | ⏳ 待 prepare | — | — |
| [YunaiV/ruoyi-vue-pro](https://github.com/YunaiV/ruoyi-vue-pro) | ⏳ 待 prepare | — | — |

延后：odoo/erpnext/magento（裁剪地狱）。原名单 7 仓中 crawl4ai/firecrawl/MoneyPrinterTurbo 三仓经盘上查证已有全链，不重做。台账：`/usr-data/data2/repos/crossborder-projects/PROGRESS.md`。
