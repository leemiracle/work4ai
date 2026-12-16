<!-- source: DeepWiki mcp.deepwiki.com · repo TIGER-AI-Lab/WebsiteBench · extra page Browser Capture, Visual Checks and Runtime Plumbing · fetched 2026-11-16 -->

# Browser Capture, Visual Checks and Runtime Plumbing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/1password-web/tests/websitebench/harbor/capture.py](tasks/1password-web/tests/websitebench/harbor/capture.py)
- [tasks/1password-web/tests/websitebench/harbor/runtime_socket.py](tasks/1password-web/tests/websitebench/harbor/runtime_socket.py)
- [tasks/33/tests/websitebench/harbor/capture.py](tasks/33/tests/websitebench/harbor/capture.py)
- [tasks/33/tests/websitebench/harbor/runtime_socket.py](tasks/33/tests/websitebench/harbor/runtime_socket.py)
- [tasks/ace-hardware/tests/websitebench/harbor/capture.py](tasks/ace-hardware/tests/websitebench/harbor/capture.py)
- [tasks/ace-hardware/tests/websitebench/harbor/runtime_socket.py](tasks/ace-hardware/tests/websitebench/harbor/runtime_socket.py)
- [tasks/airtable/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/airtable/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/airtable/tests/websitebench/harbor/capture.py](tasks/airtable/tests/websitebench/harbor/capture.py)
- [tasks/airtable/tests/websitebench/harbor/compiler.py](tasks/airtable/tests/websitebench/harbor/compiler.py)
- [tasks/amazon-home-services/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/amazon-home-services/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/amazon-home-services/tests/websitebench/harbor/capture.py](tasks/amazon-home-services/tests/websitebench/harbor/capture.py)
- [tasks/amazon-home-services/tests/websitebench/harbor/runtime_socket.py](tasks/amazon-home-services/tests/websitebench/harbor/runtime_socket.py)
- [tasks/amazon/tests/websitebench/harbor/capture.py](tasks/amazon/tests/websitebench/harbor/capture.py)
- [tasks/amazon/tests/websitebench/harbor/compiler.py](tasks/amazon/tests/websitebench/harbor/compiler.py)
- [tasks/amazon/tests/websitebench/harbor/runtime_socket.py](tasks/amazon/tests/websitebench/harbor/runtime_socket.py)
- [tasks/amc-theatres/tests/fixtures/visual-route-selector-contract.json](tasks/amc-theatres/tests/fixtures/visual-route-selector-contract.json)
- [tasks/amc-theatres/tests/websitebench/harbor/capture.py](tasks/amc-theatres/tests/websitebench/harbor/capture.py)
- [tasks/amc-theatres/tests/websitebench/harbor/runtime_socket.py](tasks/amc-theatres/tests/websitebench/harbor/runtime_socket.py)
- [tasks/angi/tests/fixtures/visual-route-selector-contract.json](tasks/angi/tests/fixtures/visual-route-selector-contract.json)
- [tasks/angi/tests/websitebench/harbor/capture.py](tasks/angi/tests/websitebench/harbor/capture.py)
- [tasks/angi/tests/websitebench/harbor/runtime_socket.py](tasks/angi/tests/websitebench/harbor/runtime_socket.py)
- [tasks/apple/tests/fixtures/visual-route-selector-contract.json](tasks/apple/tests/fixtures/visual-route-selector-contract.json)
- [tasks/apple/tests/websitebench/harbor/capture.py](tasks/apple/tests/websitebench/harbor/capture.py)
- [tasks/apple/tests/websitebench/harbor/compiler.py](tasks/apple/tests/websitebench/harbor/compiler.py)
- [tasks/apple/tests/websitebench/harbor/runtime_socket.py](tasks/apple/tests/websitebench/harbor/runtime_socket.py)
- [tasks/article/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/article/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/article/tests/fixtures/visual-route-selector-contract.json](tasks/article/tests/fixtures/visual-route-selector-contract.json)
- [tasks/article/tests/websitebench/harbor/capture.py](tasks/article/tests/websitebench/harbor/capture.py)
- [tasks/article/tests/websitebench/harbor/compiler.py](tasks/article/tests/websitebench/harbor/compiler.py)
- [tasks/article/tests/websitebench/harbor/runtime_socket.py](tasks/article/tests/websitebench/harbor/runtime_socket.py)
- [tasks/asana/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/asana/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/asana/tests/fixtures/visual-route-selector-contract.json](tasks/asana/tests/fixtures/visual-route-selector-contract.json)
- [tasks/asana/tests/websitebench/harbor/capture.py](tasks/asana/tests/websitebench/harbor/capture.py)
- [tasks/asana/tests/websitebench/harbor/compiler.py](tasks/asana/tests/websitebench/harbor/compiler.py)
- [tasks/asana/tests/websitebench/harbor/runtime_socket.py](tasks/asana/tests/websitebench/harbor/runtime_socket.py)
- [tasks/aspca-pet-insurance/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/aspca-pet-insurance/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/aspca-pet-insurance/tests/websitebench/harbor/capture.py](tasks/aspca-pet-insurance/tests/websitebench/harbor/capture.py)
- [tasks/aspca-pet-insurance/tests/websitebench/harbor/compiler.py](tasks/aspca-pet-insurance/tests/websitebench/harbor/compiler.py)
- [tasks/aspca-pet-insurance/tests/websitebench/harbor/runtime_socket.py](tasks/aspca-pet-insurance/tests/websitebench/harbor/runtime_socket.py)
- [tasks/autoslash/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/autoslash/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/autoslash/tests/websitebench/harbor/capture.py](tasks/autoslash/tests/websitebench/harbor/capture.py)
- [tasks/autoslash/tests/websitebench/harbor/runtime_socket.py](tasks/autoslash/tests/websitebench/harbor/runtime_socket.py)
- [tasks/autotrader/tests/fixtures/visual-route-selector-contract.json](tasks/autotrader/tests/fixtures/visual-route-selector-contract.json)
- [tasks/autotrader/tests/websitebench/harbor/capture.py](tasks/autotrader/tests/websitebench/harbor/capture.py)
- [tasks/autotrader/tests/websitebench/harbor/runtime_socket.py](tasks/autotrader/tests/websitebench/harbor/runtime_socket.py)
- [tasks/backcountry/tests/fixtures/visual-route-selector-contract.json](tasks/backcountry/tests/fixtures/visual-route-selector-contract.json)
- [tasks/backcountry/tests/websitebench/harbor/capture.py](tasks/backcountry/tests/websitebench/harbor/capture.py)
- [tasks/backcountry/tests/websitebench/harbor/compiler.py](tasks/backcountry/tests/websitebench/harbor/compiler.py)
- [tasks/backcountry/tests/websitebench/harbor/runtime_socket.py](tasks/backcountry/tests/websitebench/harbor/runtime_socket.py)
- [tasks/bean-box/tests/websitebench/harbor/capture.py](tasks/bean-box/tests/websitebench/harbor/capture.py)
- [tasks/bean-box/tests/websitebench/harbor/compiler.py](tasks/bean-box/tests/websitebench/harbor/compiler.py)
- [tasks/bean-box/tests/websitebench/harbor/runtime_socket.py](tasks/bean-box/tests/websitebench/harbor/runtime_socket.py)
- [tasks/beeradvocate/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/beeradvocate/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/beeradvocate/tests/websitebench/harbor/capture.py](tasks/beeradvocate/tests/websitebench/harbor/capture.py)
- [tasks/beeradvocate/tests/websitebench/harbor/runtime_socket.py](tasks/beeradvocate/tests/websitebench/harbor/runtime_socket.py)
- [tasks/blinkist/tests/websitebench/harbor/capture.py](tasks/blinkist/tests/websitebench/harbor/capture.py)
- [tasks/blinkist/tests/websitebench/harbor/compiler.py](tasks/blinkist/tests/websitebench/harbor/compiler.py)
- [tasks/blinkist/tests/websitebench/harbor/runtime_socket.py](tasks/blinkist/tests/websitebench/harbor/runtime_socket.py)
- [tasks/blueapron/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/blueapron/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/blueapron/tests/fixtures/visual-route-selector-contract.json](tasks/blueapron/tests/fixtures/visual-route-selector-contract.json)
- [tasks/blueapron/tests/websitebench/harbor/capture.py](tasks/blueapron/tests/websitebench/harbor/capture.py)
- [tasks/blueapron/tests/websitebench/harbor/compiler.py](tasks/blueapron/tests/websitebench/harbor/compiler.py)
- [tasks/blueapron/tests/websitebench/harbor/runtime_socket.py](tasks/blueapron/tests/websitebench/harbor/runtime_socket.py)
- [tasks/bluemercury/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/bluemercury/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/bluemercury/tests/websitebench/harbor/capture.py](tasks/bluemercury/tests/websitebench/harbor/capture.py)
- [tasks/bluemercury/tests/websitebench/harbor/runtime_socket.py](tasks/bluemercury/tests/websitebench/harbor/runtime_socket.py)
- [tasks/boardgamegeek/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/boardgamegeek/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/boardgamegeek/tests/fixtures/visual-route-selector-contract.json](tasks/boardgamegeek/tests/fixtures/visual-route-selector-contract.json)
- [tasks/boardgamegeek/tests/websitebench/harbor/capture.py](tasks/boardgamegeek/tests/websitebench/harbor/capture.py)
- [tasks/boardgamegeek/tests/websitebench/harbor/runtime_socket.py](tasks/boardgamegeek/tests/websitebench/harbor/runtime_socket.py)
- [tasks/bookshop/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/bookshop/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/bookshop/tests/fixtures/visual-route-selector-contract.json](tasks/bookshop/tests/fixtures/visual-route-selector-contract.json)
- [tasks/bookshop/tests/websitebench/harbor/capture.py](tasks/bookshop/tests/websitebench/harbor/capture.py)
- [tasks/bookshop/tests/websitebench/harbor/runtime_socket.py](tasks/bookshop/tests/websitebench/harbor/runtime_socket.py)
- [tasks/breakoutgames-2/tests/fixtures/visual-route-selector-contract.json](tasks/breakoutgames-2/tests/fixtures/visual-route-selector-contract.json)
- [tasks/breakoutgames-2/tests/websitebench/harbor/capture.py](tasks/breakoutgames-2/tests/websitebench/harbor/capture.py)
- [tasks/breakoutgames-2/tests/websitebench/harbor/runtime_socket.py](tasks/breakoutgames-2/tests/websitebench/harbor/runtime_socket.py)
- [tasks/brooklinen/tests/fixtures/visual-route-selector-contract.json](tasks/brooklinen/tests/fixtures/visual-route-selector-contract.json)
- [tasks/brooklinen/tests/websitebench/harbor/capture.py](tasks/brooklinen/tests/websitebench/harbor/capture.py)
- [tasks/brooklinen/tests/websitebench/harbor/runtime_socket.py](tasks/brooklinen/tests/websitebench/harbor/runtime_socket.py)
- [tasks/capterra/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/capterra/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/capterra/tests/websitebench/harbor/capture.py](tasks/capterra/tests/websitebench/harbor/capture.py)
- [tasks/capterra/tests/websitebench/harbor/runtime_socket.py](tasks/capterra/tests/websitebench/harbor/runtime_socket.py)
- [tasks/change/tests/websitebench/harbor/capture.py](tasks/change/tests/websitebench/harbor/capture.py)
- [tasks/change/tests/websitebench/harbor/compiler.py](tasks/change/tests/websitebench/harbor/compiler.py)
- [tasks/change/tests/websitebench/harbor/runtime_socket.py](tasks/change/tests/websitebench/harbor/runtime_socket.py)
- [tasks/columbia/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/columbia/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/columbia/tests/fixtures/visual-route-selector-contract.json](tasks/columbia/tests/fixtures/visual-route-selector-contract.json)
- [tasks/columbia/tests/websitebench/harbor/capture.py](tasks/columbia/tests/websitebench/harbor/capture.py)
- [tasks/columbia/tests/websitebench/harbor/compiler.py](tasks/columbia/tests/websitebench/harbor/compiler.py)
- [tasks/columbia/tests/websitebench/harbor/runtime_socket.py](tasks/columbia/tests/websitebench/harbor/runtime_socket.py)
- [tasks/crumbl-cookies/tests/websitebench/harbor/capture.py](tasks/crumbl-cookies/tests/websitebench/harbor/capture.py)
- [tasks/crumbl-cookies/tests/websitebench/harbor/compiler.py](tasks/crumbl-cookies/tests/websitebench/harbor/compiler.py)
- [tasks/crumbl-cookies/tests/websitebench/harbor/runtime_socket.py](tasks/crumbl-cookies/tests/websitebench/harbor/runtime_socket.py)
- [tasks/crunchyroll/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/crunchyroll/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/crunchyroll/tests/websitebench/harbor/capture.py](tasks/crunchyroll/tests/websitebench/harbor/capture.py)
- [tasks/crunchyroll/tests/websitebench/harbor/runtime_socket.py](tasks/crunchyroll/tests/websitebench/harbor/runtime_socket.py)
- [tasks/curology/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/curology/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/curology/tests/websitebench/harbor/capture.py](tasks/curology/tests/websitebench/harbor/capture.py)
- [tasks/curology/tests/websitebench/harbor/compiler.py](tasks/curology/tests/websitebench/harbor/compiler.py)
- [tasks/curology/tests/websitebench/harbor/runtime_socket.py](tasks/curology/tests/websitebench/harbor/runtime_socket.py)
- [tasks/dooney-bourke/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/dooney-bourke/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/dooney-bourke/tests/fixtures/visual-route-selector-contract.json](tasks/dooney-bourke/tests/fixtures/visual-route-selector-contract.json)
- [tasks/dooney-bourke/tests/websitebench/harbor/capture.py](tasks/dooney-bourke/tests/websitebench/harbor/capture.py)
- [tasks/dooney-bourke/tests/websitebench/harbor/compiler.py](tasks/dooney-bourke/tests/websitebench/harbor/compiler.py)
- [tasks/dooney-bourke/tests/websitebench/harbor/runtime_socket.py](tasks/dooney-bourke/tests/websitebench/harbor/runtime_socket.py)
- [tasks/eatthismuch/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/eatthismuch/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/eatthismuch/tests/fixtures/visual-route-selector-contract.json](tasks/eatthismuch/tests/fixtures/visual-route-selector-contract.json)
- [tasks/eatthismuch/tests/websitebench/harbor/capture.py](tasks/eatthismuch/tests/websitebench/harbor/capture.py)
- [tasks/eatthismuch/tests/websitebench/harbor/compiler.py](tasks/eatthismuch/tests/websitebench/harbor/compiler.py)
- [tasks/eatthismuch/tests/websitebench/harbor/runtime_socket.py](tasks/eatthismuch/tests/websitebench/harbor/runtime_socket.py)
- [tasks/etsy/tests/websitebench/harbor/capture.py](tasks/etsy/tests/websitebench/harbor/capture.py)
- [tasks/etsy/tests/websitebench/harbor/runtime_socket.py](tasks/etsy/tests/websitebench/harbor/runtime_socket.py)
- [tasks/eventbrite/tests/websitebench/harbor/capture.py](tasks/eventbrite/tests/websitebench/harbor/capture.py)
- [tasks/eventbrite/tests/websitebench/harbor/compiler.py](tasks/eventbrite/tests/websitebench/harbor/compiler.py)
- [tasks/eventbrite/tests/websitebench/harbor/runtime_socket.py](tasks/eventbrite/tests/websitebench/harbor/runtime_socket.py)
- [tasks/everydollar/tests/websitebench/harbor/capture.py](tasks/everydollar/tests/websitebench/harbor/capture.py)
- [tasks/everydollar/tests/websitebench/harbor/runtime_socket.py](tasks/everydollar/tests/websitebench/harbor/runtime_socket.py)
- [tasks/everyplate/tests/websitebench/harbor/capture.py](tasks/everyplate/tests/websitebench/harbor/capture.py)
- [tasks/everyplate/tests/websitebench/harbor/compiler.py](tasks/everyplate/tests/websitebench/harbor/compiler.py)
- [tasks/everyplate/tests/websitebench/harbor/runtime_socket.py](tasks/everyplate/tests/websitebench/harbor/runtime_socket.py)
- [tasks/fandango/tests/fixtures/visual-route-selector-contract.json](tasks/fandango/tests/fixtures/visual-route-selector-contract.json)
- [tasks/fandango/tests/websitebench/harbor/capture.py](tasks/fandango/tests/websitebench/harbor/capture.py)
- [tasks/fandango/tests/websitebench/harbor/runtime_socket.py](tasks/fandango/tests/websitebench/harbor/runtime_socket.py)
- [tasks/freshdirect/tests/fixtures/visual-route-selector-contract.json](tasks/freshdirect/tests/fixtures/visual-route-selector-contract.json)
- [tasks/freshdirect/tests/websitebench/harbor/capture.py](tasks/freshdirect/tests/websitebench/harbor/capture.py)
- [tasks/freshdirect/tests/websitebench/harbor/runtime_socket.py](tasks/freshdirect/tests/websitebench/harbor/runtime_socket.py)
- [tasks/hipcamp/tests/websitebench/harbor/capture.py](tasks/hipcamp/tests/websitebench/harbor/capture.py)
- [tasks/hipcamp/tests/websitebench/harbor/compiler.py](tasks/hipcamp/tests/websitebench/harbor/compiler.py)
- [tasks/hipcamp/tests/websitebench/harbor/runtime_socket.py](tasks/hipcamp/tests/websitebench/harbor/runtime_socket.py)
- [tasks/hmart/tests/fixtures/visual-route-selector-contract.json](tasks/hmart/tests/fixtures/visual-route-selector-contract.json)
- [tasks/hmart/tests/websitebench/harbor/capture.py](tasks/hmart/tests/websitebench/harbor/capture.py)
- [tasks/hmart/tests/websitebench/harbor/compiler.py](tasks/hmart/tests/websitebench/harbor/compiler.py)
- [tasks/hmart/tests/websitebench/harbor/runtime_socket.py](tasks/hmart/tests/websitebench/harbor/runtime_socket.py)
- [tasks/imdb/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/imdb/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/imdb/tests/websitebench/harbor/capture.py](tasks/imdb/tests/websitebench/harbor/capture.py)
- [tasks/imdb/tests/websitebench/harbor/runtime_socket.py](tasks/imdb/tests/websitebench/harbor/runtime_socket.py)
- [tasks/insureon/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/insureon/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/insureon/tests/websitebench/harbor/capture.py](tasks/insureon/tests/websitebench/harbor/capture.py)
- [tasks/insureon/tests/websitebench/harbor/runtime_socket.py](tasks/insureon/tests/websitebench/harbor/runtime_socket.py)
- [tasks/insurify/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/insurify/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/insurify/tests/websitebench/harbor/capture.py](tasks/insurify/tests/websitebench/harbor/capture.py)
- [tasks/insurify/tests/websitebench/harbor/compiler.py](tasks/insurify/tests/websitebench/harbor/compiler.py)
- [tasks/insurify/tests/websitebench/harbor/runtime_socket.py](tasks/insurify/tests/websitebench/harbor/runtime_socket.py)
- [tasks/ioby/tests/websitebench/harbor/capture.py](tasks/ioby/tests/websitebench/harbor/capture.py)
- [tasks/ioby/tests/websitebench/harbor/runtime_socket.py](tasks/ioby/tests/websitebench/harbor/runtime_socket.py)
- [tasks/kanetix-ca/tests/websitebench/harbor/capture.py](tasks/kanetix-ca/tests/websitebench/harbor/capture.py)
- [tasks/kanetix-ca/tests/websitebench/harbor/compiler.py](tasks/kanetix-ca/tests/websitebench/harbor/compiler.py)
- [tasks/kanetix-ca/tests/websitebench/harbor/runtime_socket.py](tasks/kanetix-ca/tests/websitebench/harbor/runtime_socket.py)
- [tasks/leetcode/tests/websitebench/harbor/capture.py](tasks/leetcode/tests/websitebench/harbor/capture.py)
- [tasks/leetcode/tests/websitebench/harbor/runtime_socket.py](tasks/leetcode/tests/websitebench/harbor/runtime_socket.py)
- [tasks/legalnature/tests/fixtures/visual-route-selector-contract.json](tasks/legalnature/tests/fixtures/visual-route-selector-contract.json)
- [tasks/legalnature/tests/websitebench/harbor/capture.py](tasks/legalnature/tests/websitebench/harbor/capture.py)
- [tasks/legalnature/tests/websitebench/harbor/runtime_socket.py](tasks/legalnature/tests/websitebench/harbor/runtime_socket.py)
- [tasks/linkedin/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/linkedin/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/linkedin/tests/websitebench/harbor/capture.py](tasks/linkedin/tests/websitebench/harbor/capture.py)
- [tasks/linkedin/tests/websitebench/harbor/compiler.py](tasks/linkedin/tests/websitebench/harbor/compiler.py)
- [tasks/linkedin/tests/websitebench/harbor/runtime_socket.py](tasks/linkedin/tests/websitebench/harbor/runtime_socket.py)
- [tasks/llbean/tests/fixtures/visual-route-selector-contract.json](tasks/llbean/tests/fixtures/visual-route-selector-contract.json)
- [tasks/llbean/tests/websitebench/harbor/capture.py](tasks/llbean/tests/websitebench/harbor/capture.py)
- [tasks/llbean/tests/websitebench/harbor/runtime_socket.py](tasks/llbean/tests/websitebench/harbor/runtime_socket.py)
- [tasks/lowes/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/lowes/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/lowes/tests/fixtures/visual-route-selector-contract.json](tasks/lowes/tests/fixtures/visual-route-selector-contract.json)
- [tasks/lowes/tests/websitebench/harbor/capture.py](tasks/lowes/tests/websitebench/harbor/capture.py)
- [tasks/lowes/tests/websitebench/harbor/compiler.py](tasks/lowes/tests/websitebench/harbor/compiler.py)
- [tasks/lowes/tests/websitebench/harbor/runtime_socket.py](tasks/lowes/tests/websitebench/harbor/runtime_socket.py)
- [tasks/medium/tests/fixtures/visual-route-selector-contract.json](tasks/medium/tests/fixtures/visual-route-selector-contract.json)
- [tasks/medium/tests/websitebench/harbor/capture.py](tasks/medium/tests/websitebench/harbor/capture.py)
- [tasks/medium/tests/websitebench/harbor/runtime_socket.py](tasks/medium/tests/websitebench/harbor/runtime_socket.py)
- [tasks/meetup/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/meetup/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/meetup/tests/websitebench/harbor/capture.py](tasks/meetup/tests/websitebench/harbor/capture.py)
- [tasks/meetup/tests/websitebench/harbor/compiler.py](tasks/meetup/tests/websitebench/harbor/compiler.py)
- [tasks/meetup/tests/websitebench/harbor/runtime_socket.py](tasks/meetup/tests/websitebench/harbor/runtime_socket.py)
- [tasks/notion/tests/websitebench/harbor/capture.py](tasks/notion/tests/websitebench/harbor/capture.py)
- [tasks/notion/tests/websitebench/harbor/runtime_socket.py](tasks/notion/tests/websitebench/harbor/runtime_socket.py)
- [tasks/ollie/tests/websitebench/harbor/capture.py](tasks/ollie/tests/websitebench/harbor/capture.py)
- [tasks/ollie/tests/websitebench/harbor/runtime_socket.py](tasks/ollie/tests/websitebench/harbor/runtime_socket.py)
- [tasks/ontario-parks/tests/websitebench/harbor/capture.py](tasks/ontario-parks/tests/websitebench/harbor/capture.py)
- [tasks/ontario-parks/tests/websitebench/harbor/compiler.py](tasks/ontario-parks/tests/websitebench/harbor/compiler.py)
- [tasks/ontario-parks/tests/websitebench/harbor/runtime_socket.py](tasks/ontario-parks/tests/websitebench/harbor/runtime_socket.py)
- [tasks/opentable/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/opentable/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/opentable/tests/websitebench/harbor/capture.py](tasks/opentable/tests/websitebench/harbor/capture.py)
- [tasks/opentable/tests/websitebench/harbor/runtime_socket.py](tasks/opentable/tests/websitebench/harbor/runtime_socket.py)
- [tasks/petco/tests/fixtures/visual-route-selector-contract.json](tasks/petco/tests/fixtures/visual-route-selector-contract.json)
- [tasks/petco/tests/websitebench/harbor/capture.py](tasks/petco/tests/websitebench/harbor/capture.py)
- [tasks/petco/tests/websitebench/harbor/compiler.py](tasks/petco/tests/websitebench/harbor/compiler.py)
- [tasks/petco/tests/websitebench/harbor/runtime_socket.py](tasks/petco/tests/websitebench/harbor/runtime_socket.py)
- [tasks/petfinder/tests/websitebench/harbor/capture.py](tasks/petfinder/tests/websitebench/harbor/capture.py)
- [tasks/petfinder/tests/websitebench/harbor/compiler.py](tasks/petfinder/tests/websitebench/harbor/compiler.py)
- [tasks/petfinder/tests/websitebench/harbor/runtime_socket.py](tasks/petfinder/tests/websitebench/harbor/runtime_socket.py)
- [tasks/petsmart/tests/fixtures/visual-route-selector-contract.json](tasks/petsmart/tests/fixtures/visual-route-selector-contract.json)
- [tasks/petsmart/tests/websitebench/harbor/capture.py](tasks/petsmart/tests/websitebench/harbor/capture.py)
- [tasks/petsmart/tests/websitebench/harbor/runtime_socket.py](tasks/petsmart/tests/websitebench/harbor/runtime_socket.py)
- [tasks/ratemyprofessors/tests/websitebench/harbor/capture.py](tasks/ratemyprofessors/tests/websitebench/harbor/capture.py)
- [tasks/ratemyprofessors/tests/websitebench/harbor/runtime_socket.py](tasks/ratemyprofessors/tests/websitebench/harbor/runtime_socket.py)
- [tasks/resy/tests/fixtures/visual-route-selector-contract.json](tasks/resy/tests/fixtures/visual-route-selector-contract.json)
- [tasks/resy/tests/websitebench/harbor/capture.py](tasks/resy/tests/websitebench/harbor/capture.py)
- [tasks/resy/tests/websitebench/harbor/compiler.py](tasks/resy/tests/websitebench/harbor/compiler.py)
- [tasks/resy/tests/websitebench/harbor/runtime_socket.py](tasks/resy/tests/websitebench/harbor/runtime_socket.py)
- [tasks/simplify-jobs/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/simplify-jobs/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/simplify-jobs/tests/websitebench/harbor/capture.py](tasks/simplify-jobs/tests/websitebench/harbor/capture.py)
- [tasks/simplify-jobs/tests/websitebench/harbor/compiler.py](tasks/simplify-jobs/tests/websitebench/harbor/compiler.py)
- [tasks/simplify-jobs/tests/websitebench/harbor/runtime_socket.py](tasks/simplify-jobs/tests/websitebench/harbor/runtime_socket.py)
- [tasks/target/tests/fixtures/visual-route-selector-contract.json](tasks/target/tests/fixtures/visual-route-selector-contract.json)
- [tasks/target/tests/websitebench/harbor/capture.py](tasks/target/tests/websitebench/harbor/capture.py)
- [tasks/target/tests/websitebench/harbor/compiler.py](tasks/target/tests/websitebench/harbor/compiler.py)
- [tasks/target/tests/websitebench/harbor/runtime_socket.py](tasks/target/tests/websitebench/harbor/runtime_socket.py)
- [tasks/taskrabbit/environment/candidate-abi/websitebench/harbor/compiler.py](tasks/taskrabbit/environment/candidate-abi/websitebench/harbor/compiler.py)
- [tasks/taskrabbit/tests/websitebench/harbor/capture.py](tasks/taskrabbit/tests/websitebench/harbor/capture.py)
- [tasks/taskrabbit/tests/websitebench/harbor/runtime_socket.py](tasks/taskrabbit/tests/websitebench/harbor/runtime_socket.py)
- [tasks/tripadvisor/tests/websitebench/harbor/capture.py](tasks/tripadvisor/tests/websitebench/harbor/capture.py)
- [tasks/tripadvisor/tests/websitebench/harbor/runtime_socket.py](tasks/tripadvisor/tests/websitebench/harbor/runtime_socket.py)
- [tasks/tripit/tests/websitebench/harbor/capture.py](tasks/tripit/tests/websitebench/harbor/capture.py)
- [tasks/tripit/tests/websitebench/harbor/runtime_socket.py](tasks/tripit/tests/websitebench/harbor/runtime_socket.py)
- [tasks/ubereats/tests/websitebench/harbor/capture.py](tasks/ubereats/tests/websitebench/harbor/capture.py)
- [tasks/ubereats/tests/websitebench/harbor/compiler.py](tasks/ubereats/tests/websitebench/harbor/compiler.py)
- [tasks/ubereats/tests/websitebench/harbor/runtime_socket.py](tasks/ubereats/tests/websitebench/harbor/runtime_socket.py)
- [tasks/warbyparker/tests/websitebench/harbor/capture.py](tasks/warbyparker/tests/websitebench/harbor/capture.py)
- [tasks/warbyparker/tests/websitebench/harbor/compiler.py](tasks/warbyparker/tests/websitebench/harbor/compiler.py)
- [tasks/warbyparker/tests/websitebench/harbor/runtime_socket.py](tasks/warbyparker/tests/websitebench/harbor/runtime_socket.py)
- [tasks/wayfair/tests/fixtures/visual-route-selector-contract.json](tasks/wayfair/tests/fixtures/visual-route-selector-contract.json)
- [tasks/wayfair/tests/websitebench/harbor/capture.py](tasks/wayfair/tests/websitebench/harbor/capture.py)
- [tasks/wayfair/tests/websitebench/harbor/runtime_socket.py](tasks/wayfair/tests/websitebench/harbor/runtime_socket.py)
- [tasks/zennioptical/tests/fixtures/visual-route-selector-contract.json](tasks/zennioptical/tests/fixtures/visual-route-selector-contract.json)
- [tasks/zennioptical/tests/websitebench/harbor/capture.py](tasks/zennioptical/tests/websitebench/harbor/capture.py)
- [tasks/zennioptical/tests/websitebench/harbor/runtime_socket.py](tasks/zennioptical/tests/websitebench/harbor/runtime_socket.py)

</details>



## Purpose and Scope
This section covers the verification sub-components responsible for browser state capture, process attestation, compilation plumbing, and visual scoring contracts within the `websitebench.harbor` package. Specifically, it details the implementation of execution capture (`capture.py`), runtime socket validation (`runtime_socket.py`), workspace compilation (`compiler.py`), and the visual route selection contract (`visual-route-selector-contract.json`).

---

## 1. Browser Capture Engine (`capture.py`)

The `capture.py` module executes Harbor validation suites against reference and target applications to produce observations and reference traces [tasks/zennioptical/tests/websitebench/harbor/capture.py:1-2](). It manages test sharding, stall detection, and retry policies for browser actions.

### Key Configuration and Constants
- `REFERENCE_CAPTURE_SHARDS`: Configured as `32` to decouple test partitioning from the number of concurrent worker processes [tasks/zennioptical/tests/websitebench/harbor/capture.py:96-96]().
- `CAPTURE_CASE_ATTEMPTS`: Bounded at `2` execution attempts per case to tolerate transient browser timing faults [tasks/zennioptical/tests/websitebench/harbor/capture.py:100-101]().
- `_NONINTERACTIVE_VISUAL_SETUP_CLICKS`: An explicit allowlist of site, checkpoint, viewport, and selector tuples defining non-interactable visual setup clicks (e.g. frozen mobile layouts) [tasks/zennioptical/tests/websitebench/harbor/capture.py:132-132]().

```mermaid
graph TD
    A["HarborRunner"] -->| "Partition Cases" | B["_capture_stall_max_rounds"]
    B --> C["ShardWorkerPool"]
    C -->| "Execute Attempt" | D["_capture_case"]
    D -->| "Validate Actions" | E["_run_actions"]
    E -->| "Record Observation" | F["REFERENCE_OBSERVATIONS_SCHEMA"]
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for browser capture execution.*

Sources: `tasks/zennioptical/tests/websitebench/harbor/capture.py:82-125`()

---

## 2. Runtime Plumbing and Socket Attestation (`runtime_socket.py`)

The `runtime_socket.py` module proves that a listening TCP port belongs to an attested candidate process rather than a stray background daemon or hijacked port [tasks/linkedin/tests/websitebench/harbor/runtime_socket.py:1-2]().

### Process and Socket Inspection
The core function `owns_tcp_listener` reads directly from the Linux `/proc` filesystem:
1. Opens `/proc/<pid>/stat` to verify the process state is not a zombie (`Z`) and that its parent matches `parent_pid` [tasks/linkedin/tests/websitebench/harbor/runtime_socket.py:10-14]().
2. Scans `/proc/<pid>/fd` to collect open socket inode identifiers (`socket:[inode]`) [tasks/linkedin/tests/websitebench/harbor/runtime_socket.py:15-22]().
3. Inspects `/proc/<pid>/net/tcp` and `tcp6` tables to match listening socket states (`0A`) against the target `port` and collected inode set [tasks/linkedin/tests/websitebench/harbor/runtime_socket.py:25-36]().

```python
# Conceptual mapping of function signature in tasks/linkedin/tests/websitebench/harbor/runtime_socket.py
def owns_tcp_listener(pid: int, port: int, parent_pid: int) -> bool: ...
```

Sources: `tasks/linkedin/tests/websitebench/harbor/runtime_socket.py:9-38`()

---

## 3. Compilation and Sandbox Integration (`compiler.py` / `sandbox.py`)

The compiler modules (found across task workspaces such as `tasks/hmart/tests/websitebench/harbor/compiler.py`) orchestrate candidate build processes. They consume raw agent submissions, execute `compile.sh`, set up deterministic environment variables (`HOST`, `PORT`, `DATA_DIR`, `SEED`, `TZ`), and bind the application to standard candidate ABIs.

---

## 4. Visual Route Selector Contracts and SSIM Visual Scoring

Visual verification relies on strict route-to-selector contracts that validate layout fidelity between reference solutions and candidate outputs.

### Visual Route Selector Contract Schema
Tasks bundle a `visual-route-selector-contract.json` fixture that dictates how route probes evaluate rendered elements [tasks/target/tests/fixtures/visual-route-selector-contract.json:1-20]().

```json
{
  "evidence": {
    "kind": "reference-route-probe",
    "runtime": "materials/target/task/reference/run.sh",
    "session": "fresh-public"
  },
  "pairs": [
    {
      "effective_route": "/",
      "matched": true,
      "route": "/",
      "selector": {
        "css": "body"
      },
      "status": 200
    }
  ],
  "schema": "websitebench.harbor.visual-route-selector-contract",
  "site_id": "target"
}
```
[tasks/target/tests/fixtures/visual-route-selector-contract.json:1-20]()

```mermaid
graph TD
    A["VisualRouteSelectorContract"] -->| "Load Schema" | B["websitebench.harbor.visual-route-selector-contract"]
    B --> C["ReferenceRouteProbe"]
    C -->| "Execute Route" | D["SelectorEvaluation"]
    D -->| "SSIM Checkpoint" | E["VisualScoreOutput"]
```
*Diagram 2: Mapping of visual verification fixtures to scoring code entities.*

Sources: `tasks/target/tests/fixtures/visual-route-selector-contract.json:1-20`()

---

