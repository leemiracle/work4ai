<!-- source: DeepWiki mcp.deepwiki.com · repo TIGER-AI-Lab/WebsiteBench · extra page Formal Checks, Invariants and Qualification · fetched 2026-11-16 -->

# Formal Checks, Invariants and Qualification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/1password-web/tests/websitebench/harbor/business_invariants.py](tasks/1password-web/tests/websitebench/harbor/business_invariants.py)
- [tasks/1password-web/tests/websitebench/harbor/formal.py](tasks/1password-web/tests/websitebench/harbor/formal.py)
- [tasks/1password-web/tests/websitebench/harbor/incremental_formal.py](tasks/1password-web/tests/websitebench/harbor/incremental_formal.py)
- [tasks/1password-web/tests/websitebench/harbor/judge.py](tasks/1password-web/tests/websitebench/harbor/judge.py)
- [tasks/1password-web/tests/websitebench/harbor/qualification.py](tasks/1password-web/tests/websitebench/harbor/qualification.py)
- [tasks/1password-web/tests/websitebench/harbor/redundancy.py](tasks/1password-web/tests/websitebench/harbor/redundancy.py)
- [tasks/1password-web/tests/websitebench/harbor/trusted_check.py](tasks/1password-web/tests/websitebench/harbor/trusted_check.py)
- [tasks/33/tests/websitebench/harbor/business_invariants.py](tasks/33/tests/websitebench/harbor/business_invariants.py)
- [tasks/33/tests/websitebench/harbor/formal.py](tasks/33/tests/websitebench/harbor/formal.py)
- [tasks/33/tests/websitebench/harbor/incremental_formal.py](tasks/33/tests/websitebench/harbor/incremental_formal.py)
- [tasks/33/tests/websitebench/harbor/judge.py](tasks/33/tests/websitebench/harbor/judge.py)
- [tasks/33/tests/websitebench/harbor/qualification.py](tasks/33/tests/websitebench/harbor/qualification.py)
- [tasks/33/tests/websitebench/harbor/redundancy.py](tasks/33/tests/websitebench/harbor/redundancy.py)
- [tasks/33/tests/websitebench/harbor/trusted_check.py](tasks/33/tests/websitebench/harbor/trusted_check.py)
- [tasks/ace-hardware/tests/websitebench/harbor/business_invariants.py](tasks/ace-hardware/tests/websitebench/harbor/business_invariants.py)
- [tasks/ace-hardware/tests/websitebench/harbor/formal.py](tasks/ace-hardware/tests/websitebench/harbor/formal.py)
- [tasks/ace-hardware/tests/websitebench/harbor/incremental_formal.py](tasks/ace-hardware/tests/websitebench/harbor/incremental_formal.py)
- [tasks/ace-hardware/tests/websitebench/harbor/judge.py](tasks/ace-hardware/tests/websitebench/harbor/judge.py)
- [tasks/ace-hardware/tests/websitebench/harbor/qualification.py](tasks/ace-hardware/tests/websitebench/harbor/qualification.py)
- [tasks/ace-hardware/tests/websitebench/harbor/redundancy.py](tasks/ace-hardware/tests/websitebench/harbor/redundancy.py)
- [tasks/ace-hardware/tests/websitebench/harbor/trusted_check.py](tasks/ace-hardware/tests/websitebench/harbor/trusted_check.py)
- [tasks/airtable/tests/websitebench/harbor/business_invariants.py](tasks/airtable/tests/websitebench/harbor/business_invariants.py)
- [tasks/airtable/tests/websitebench/harbor/formal.py](tasks/airtable/tests/websitebench/harbor/formal.py)
- [tasks/airtable/tests/websitebench/harbor/incremental_formal.py](tasks/airtable/tests/websitebench/harbor/incremental_formal.py)
- [tasks/airtable/tests/websitebench/harbor/judge.py](tasks/airtable/tests/websitebench/harbor/judge.py)
- [tasks/airtable/tests/websitebench/harbor/qualification.py](tasks/airtable/tests/websitebench/harbor/qualification.py)
- [tasks/airtable/tests/websitebench/harbor/redundancy.py](tasks/airtable/tests/websitebench/harbor/redundancy.py)
- [tasks/airtable/tests/websitebench/harbor/trusted_check.py](tasks/airtable/tests/websitebench/harbor/trusted_check.py)
- [tasks/amazon-home-services/tests/websitebench/harbor/business_invariants.py](tasks/amazon-home-services/tests/websitebench/harbor/business_invariants.py)
- [tasks/amazon-home-services/tests/websitebench/harbor/formal.py](tasks/amazon-home-services/tests/websitebench/harbor/formal.py)
- [tasks/amazon-home-services/tests/websitebench/harbor/incremental_formal.py](tasks/amazon-home-services/tests/websitebench/harbor/incremental_formal.py)
- [tasks/amazon-home-services/tests/websitebench/harbor/judge.py](tasks/amazon-home-services/tests/websitebench/harbor/judge.py)
- [tasks/amazon-home-services/tests/websitebench/harbor/qualification.py](tasks/amazon-home-services/tests/websitebench/harbor/qualification.py)
- [tasks/amazon-home-services/tests/websitebench/harbor/redundancy.py](tasks/amazon-home-services/tests/websitebench/harbor/redundancy.py)
- [tasks/amazon-home-services/tests/websitebench/harbor/trusted_check.py](tasks/amazon-home-services/tests/websitebench/harbor/trusted_check.py)
- [tasks/amazon/tests/websitebench/harbor/business_invariants.py](tasks/amazon/tests/websitebench/harbor/business_invariants.py)
- [tasks/amazon/tests/websitebench/harbor/formal.py](tasks/amazon/tests/websitebench/harbor/formal.py)
- [tasks/amazon/tests/websitebench/harbor/incremental_formal.py](tasks/amazon/tests/websitebench/harbor/incremental_formal.py)
- [tasks/amazon/tests/websitebench/harbor/judge.py](tasks/amazon/tests/websitebench/harbor/judge.py)
- [tasks/amazon/tests/websitebench/harbor/qualification.py](tasks/amazon/tests/websitebench/harbor/qualification.py)
- [tasks/amazon/tests/websitebench/harbor/redundancy.py](tasks/amazon/tests/websitebench/harbor/redundancy.py)
- [tasks/amazon/tests/websitebench/harbor/trusted_check.py](tasks/amazon/tests/websitebench/harbor/trusted_check.py)
- [tasks/amc-theatres/tests/websitebench/harbor/business_invariants.py](tasks/amc-theatres/tests/websitebench/harbor/business_invariants.py)
- [tasks/amc-theatres/tests/websitebench/harbor/formal.py](tasks/amc-theatres/tests/websitebench/harbor/formal.py)
- [tasks/amc-theatres/tests/websitebench/harbor/incremental_formal.py](tasks/amc-theatres/tests/websitebench/harbor/incremental_formal.py)
- [tasks/amc-theatres/tests/websitebench/harbor/judge.py](tasks/amc-theatres/tests/websitebench/harbor/judge.py)
- [tasks/amc-theatres/tests/websitebench/harbor/qualification.py](tasks/amc-theatres/tests/websitebench/harbor/qualification.py)
- [tasks/amc-theatres/tests/websitebench/harbor/redundancy.py](tasks/amc-theatres/tests/websitebench/harbor/redundancy.py)
- [tasks/amc-theatres/tests/websitebench/harbor/trusted_check.py](tasks/amc-theatres/tests/websitebench/harbor/trusted_check.py)
- [tasks/angi/tests/websitebench/harbor/business_invariants.py](tasks/angi/tests/websitebench/harbor/business_invariants.py)
- [tasks/angi/tests/websitebench/harbor/formal.py](tasks/angi/tests/websitebench/harbor/formal.py)
- [tasks/angi/tests/websitebench/harbor/incremental_formal.py](tasks/angi/tests/websitebench/harbor/incremental_formal.py)
- [tasks/angi/tests/websitebench/harbor/judge.py](tasks/angi/tests/websitebench/harbor/judge.py)
- [tasks/angi/tests/websitebench/harbor/qualification.py](tasks/angi/tests/websitebench/harbor/qualification.py)
- [tasks/angi/tests/websitebench/harbor/redundancy.py](tasks/angi/tests/websitebench/harbor/redundancy.py)
- [tasks/angi/tests/websitebench/harbor/trusted_check.py](tasks/angi/tests/websitebench/harbor/trusted_check.py)
- [tasks/apple/tests/websitebench/harbor/business_invariants.py](tasks/apple/tests/websitebench/harbor/business_invariants.py)
- [tasks/apple/tests/websitebench/harbor/formal.py](tasks/apple/tests/websitebench/harbor/formal.py)
- [tasks/apple/tests/websitebench/harbor/incremental_formal.py](tasks/apple/tests/websitebench/harbor/incremental_formal.py)
- [tasks/apple/tests/websitebench/harbor/judge.py](tasks/apple/tests/websitebench/harbor/judge.py)
- [tasks/apple/tests/websitebench/harbor/qualification.py](tasks/apple/tests/websitebench/harbor/qualification.py)
- [tasks/apple/tests/websitebench/harbor/redundancy.py](tasks/apple/tests/websitebench/harbor/redundancy.py)
- [tasks/apple/tests/websitebench/harbor/trusted_check.py](tasks/apple/tests/websitebench/harbor/trusted_check.py)
- [tasks/article/tests/websitebench/harbor/business_invariants.py](tasks/article/tests/websitebench/harbor/business_invariants.py)
- [tasks/article/tests/websitebench/harbor/formal.py](tasks/article/tests/websitebench/harbor/formal.py)
- [tasks/article/tests/websitebench/harbor/incremental_formal.py](tasks/article/tests/websitebench/harbor/incremental_formal.py)
- [tasks/article/tests/websitebench/harbor/judge.py](tasks/article/tests/websitebench/harbor/judge.py)
- [tasks/article/tests/websitebench/harbor/qualification.py](tasks/article/tests/websitebench/harbor/qualification.py)
- [tasks/article/tests/websitebench/harbor/redundancy.py](tasks/article/tests/websitebench/harbor/redundancy.py)
- [tasks/article/tests/websitebench/harbor/trusted_check.py](tasks/article/tests/websitebench/harbor/trusted_check.py)
- [tasks/asana/tests/websitebench/harbor/business_invariants.py](tasks/asana/tests/websitebench/harbor/business_invariants.py)
- [tasks/asana/tests/websitebench/harbor/formal.py](tasks/asana/tests/websitebench/harbor/formal.py)
- [tasks/asana/tests/websitebench/harbor/incremental_formal.py](tasks/asana/tests/websitebench/harbor/incremental_formal.py)
- [tasks/asana/tests/websitebench/harbor/judge.py](tasks/asana/tests/websitebench/harbor/judge.py)
- [tasks/asana/tests/websitebench/harbor/qualification.py](tasks/asana/tests/websitebench/harbor/qualification.py)
- [tasks/asana/tests/websitebench/harbor/redundancy.py](tasks/asana/tests/websitebench/harbor/redundancy.py)
- [tasks/asana/tests/websitebench/harbor/trusted_check.py](tasks/asana/tests/websitebench/harbor/trusted_check.py)
- [tasks/aspca-pet-insurance/tests/websitebench/harbor/business_invariants.py](tasks/aspca-pet-insurance/tests/websitebench/harbor/business_invariants.py)
- [tasks/aspca-pet-insurance/tests/websitebench/harbor/formal.py](tasks/aspca-pet-insurance/tests/websitebench/harbor/formal.py)
- [tasks/aspca-pet-insurance/tests/websitebench/harbor/incremental_formal.py](tasks/aspca-pet-insurance/tests/websitebench/harbor/incremental_formal.py)
- [tasks/aspca-pet-insurance/tests/websitebench/harbor/judge.py](tasks/aspca-pet-insurance/tests/websitebench/harbor/judge.py)
- [tasks/aspca-pet-insurance/tests/websitebench/harbor/qualification.py](tasks/aspca-pet-insurance/tests/websitebench/harbor/qualification.py)
- [tasks/aspca-pet-insurance/tests/websitebench/harbor/redundancy.py](tasks/aspca-pet-insurance/tests/websitebench/harbor/redundancy.py)
- [tasks/aspca-pet-insurance/tests/websitebench/harbor/trusted_check.py](tasks/aspca-pet-insurance/tests/websitebench/harbor/trusted_check.py)
- [tasks/autoslash/tests/fixtures/cicd/t3_observable.py](tasks/autoslash/tests/fixtures/cicd/t3_observable.py)
- [tasks/autoslash/tests/websitebench/harbor/business_invariants.py](tasks/autoslash/tests/websitebench/harbor/business_invariants.py)
- [tasks/autoslash/tests/websitebench/harbor/formal.py](tasks/autoslash/tests/websitebench/harbor/formal.py)
- [tasks/autoslash/tests/websitebench/harbor/incremental_formal.py](tasks/autoslash/tests/websitebench/harbor/incremental_formal.py)
- [tasks/autoslash/tests/websitebench/harbor/judge.py](tasks/autoslash/tests/websitebench/harbor/judge.py)
- [tasks/autoslash/tests/websitebench/harbor/qualification.py](tasks/autoslash/tests/websitebench/harbor/qualification.py)
- [tasks/autoslash/tests/websitebench/harbor/redundancy.py](tasks/autoslash/tests/websitebench/harbor/redundancy.py)
- [tasks/autoslash/tests/websitebench/harbor/trusted_check.py](tasks/autoslash/tests/websitebench/harbor/trusted_check.py)
- [tasks/autotrader/tests/websitebench/harbor/business_invariants.py](tasks/autotrader/tests/websitebench/harbor/business_invariants.py)
- [tasks/autotrader/tests/websitebench/harbor/formal.py](tasks/autotrader/tests/websitebench/harbor/formal.py)
- [tasks/autotrader/tests/websitebench/harbor/incremental_formal.py](tasks/autotrader/tests/websitebench/harbor/incremental_formal.py)
- [tasks/autotrader/tests/websitebench/harbor/judge.py](tasks/autotrader/tests/websitebench/harbor/judge.py)
- [tasks/autotrader/tests/websitebench/harbor/qualification.py](tasks/autotrader/tests/websitebench/harbor/qualification.py)
- [tasks/autotrader/tests/websitebench/harbor/redundancy.py](tasks/autotrader/tests/websitebench/harbor/redundancy.py)
- [tasks/autotrader/tests/websitebench/harbor/trusted_check.py](tasks/autotrader/tests/websitebench/harbor/trusted_check.py)
- [tasks/backcountry/tests/websitebench/harbor/business_invariants.py](tasks/backcountry/tests/websitebench/harbor/business_invariants.py)
- [tasks/backcountry/tests/websitebench/harbor/formal.py](tasks/backcountry/tests/websitebench/harbor/formal.py)
- [tasks/backcountry/tests/websitebench/harbor/incremental_formal.py](tasks/backcountry/tests/websitebench/harbor/incremental_formal.py)
- [tasks/backcountry/tests/websitebench/harbor/judge.py](tasks/backcountry/tests/websitebench/harbor/judge.py)
- [tasks/backcountry/tests/websitebench/harbor/qualification.py](tasks/backcountry/tests/websitebench/harbor/qualification.py)
- [tasks/backcountry/tests/websitebench/harbor/redundancy.py](tasks/backcountry/tests/websitebench/harbor/redundancy.py)
- [tasks/backcountry/tests/websitebench/harbor/trusted_check.py](tasks/backcountry/tests/websitebench/harbor/trusted_check.py)
- [tasks/bean-box/tests/websitebench/harbor/business_invariants.py](tasks/bean-box/tests/websitebench/harbor/business_invariants.py)
- [tasks/bean-box/tests/websitebench/harbor/formal.py](tasks/bean-box/tests/websitebench/harbor/formal.py)
- [tasks/bean-box/tests/websitebench/harbor/incremental_formal.py](tasks/bean-box/tests/websitebench/harbor/incremental_formal.py)
- [tasks/bean-box/tests/websitebench/harbor/judge.py](tasks/bean-box/tests/websitebench/harbor/judge.py)
- [tasks/bean-box/tests/websitebench/harbor/qualification.py](tasks/bean-box/tests/websitebench/harbor/qualification.py)
- [tasks/bean-box/tests/websitebench/harbor/redundancy.py](tasks/bean-box/tests/websitebench/harbor/redundancy.py)
- [tasks/bean-box/tests/websitebench/harbor/trusted_check.py](tasks/bean-box/tests/websitebench/harbor/trusted_check.py)
- [tasks/beeradvocate/tests/websitebench/harbor/business_invariants.py](tasks/beeradvocate/tests/websitebench/harbor/business_invariants.py)
- [tasks/beeradvocate/tests/websitebench/harbor/formal.py](tasks/beeradvocate/tests/websitebench/harbor/formal.py)
- [tasks/beeradvocate/tests/websitebench/harbor/incremental_formal.py](tasks/beeradvocate/tests/websitebench/harbor/incremental_formal.py)
- [tasks/beeradvocate/tests/websitebench/harbor/judge.py](tasks/beeradvocate/tests/websitebench/harbor/judge.py)
- [tasks/beeradvocate/tests/websitebench/harbor/qualification.py](tasks/beeradvocate/tests/websitebench/harbor/qualification.py)
- [tasks/beeradvocate/tests/websitebench/harbor/redundancy.py](tasks/beeradvocate/tests/websitebench/harbor/redundancy.py)
- [tasks/beeradvocate/tests/websitebench/harbor/trusted_check.py](tasks/beeradvocate/tests/websitebench/harbor/trusted_check.py)
- [tasks/blinkist/tests/websitebench/harbor/business_invariants.py](tasks/blinkist/tests/websitebench/harbor/business_invariants.py)
- [tasks/blinkist/tests/websitebench/harbor/formal.py](tasks/blinkist/tests/websitebench/harbor/formal.py)
- [tasks/blinkist/tests/websitebench/harbor/incremental_formal.py](tasks/blinkist/tests/websitebench/harbor/incremental_formal.py)
- [tasks/blinkist/tests/websitebench/harbor/judge.py](tasks/blinkist/tests/websitebench/harbor/judge.py)
- [tasks/blinkist/tests/websitebench/harbor/qualification.py](tasks/blinkist/tests/websitebench/harbor/qualification.py)
- [tasks/blinkist/tests/websitebench/harbor/redundancy.py](tasks/blinkist/tests/websitebench/harbor/redundancy.py)
- [tasks/blinkist/tests/websitebench/harbor/trusted_check.py](tasks/blinkist/tests/websitebench/harbor/trusted_check.py)
- [tasks/blueapron/tests/websitebench/harbor/business_invariants.py](tasks/blueapron/tests/websitebench/harbor/business_invariants.py)
- [tasks/blueapron/tests/websitebench/harbor/formal.py](tasks/blueapron/tests/websitebench/harbor/formal.py)
- [tasks/blueapron/tests/websitebench/harbor/incremental_formal.py](tasks/blueapron/tests/websitebench/harbor/incremental_formal.py)
- [tasks/blueapron/tests/websitebench/harbor/judge.py](tasks/blueapron/tests/websitebench/harbor/judge.py)
- [tasks/blueapron/tests/websitebench/harbor/qualification.py](tasks/blueapron/tests/websitebench/harbor/qualification.py)
- [tasks/blueapron/tests/websitebench/harbor/redundancy.py](tasks/blueapron/tests/websitebench/harbor/redundancy.py)
- [tasks/blueapron/tests/websitebench/harbor/trusted_check.py](tasks/blueapron/tests/websitebench/harbor/trusted_check.py)
- [tasks/bluemercury/tests/websitebench/harbor/business_invariants.py](tasks/bluemercury/tests/websitebench/harbor/business_invariants.py)
- [tasks/bluemercury/tests/websitebench/harbor/formal.py](tasks/bluemercury/tests/websitebench/harbor/formal.py)
- [tasks/bluemercury/tests/websitebench/harbor/incremental_formal.py](tasks/bluemercury/tests/websitebench/harbor/incremental_formal.py)
- [tasks/bluemercury/tests/websitebench/harbor/judge.py](tasks/bluemercury/tests/websitebench/harbor/judge.py)
- [tasks/bluemercury/tests/websitebench/harbor/qualification.py](tasks/bluemercury/tests/websitebench/harbor/qualification.py)
- [tasks/bluemercury/tests/websitebench/harbor/redundancy.py](tasks/bluemercury/tests/websitebench/harbor/redundancy.py)
- [tasks/bluemercury/tests/websitebench/harbor/t3_observable.py](tasks/bluemercury/tests/websitebench/harbor/t3_observable.py)
- [tasks/bluemercury/tests/websitebench/harbor/trusted_check.py](tasks/bluemercury/tests/websitebench/harbor/trusted_check.py)
- [tasks/boardgamegeek/tests/websitebench/harbor/business_invariants.py](tasks/boardgamegeek/tests/websitebench/harbor/business_invariants.py)
- [tasks/boardgamegeek/tests/websitebench/harbor/formal.py](tasks/boardgamegeek/tests/websitebench/harbor/formal.py)
- [tasks/boardgamegeek/tests/websitebench/harbor/incremental_formal.py](tasks/boardgamegeek/tests/websitebench/harbor/incremental_formal.py)
- [tasks/boardgamegeek/tests/websitebench/harbor/judge.py](tasks/boardgamegeek/tests/websitebench/harbor/judge.py)
- [tasks/boardgamegeek/tests/websitebench/harbor/qualification.py](tasks/boardgamegeek/tests/websitebench/harbor/qualification.py)
- [tasks/boardgamegeek/tests/websitebench/harbor/redundancy.py](tasks/boardgamegeek/tests/websitebench/harbor/redundancy.py)
- [tasks/boardgamegeek/tests/websitebench/harbor/trusted_check.py](tasks/boardgamegeek/tests/websitebench/harbor/trusted_check.py)
- [tasks/bookshop/tests/websitebench/harbor/business_invariants.py](tasks/bookshop/tests/websitebench/harbor/business_invariants.py)
- [tasks/bookshop/tests/websitebench/harbor/formal.py](tasks/bookshop/tests/websitebench/harbor/formal.py)
- [tasks/bookshop/tests/websitebench/harbor/incremental_formal.py](tasks/bookshop/tests/websitebench/harbor/incremental_formal.py)
- [tasks/bookshop/tests/websitebench/harbor/judge.py](tasks/bookshop/tests/websitebench/harbor/judge.py)
- [tasks/bookshop/tests/websitebench/harbor/qualification.py](tasks/bookshop/tests/websitebench/harbor/qualification.py)
- [tasks/bookshop/tests/websitebench/harbor/redundancy.py](tasks/bookshop/tests/websitebench/harbor/redundancy.py)
- [tasks/bookshop/tests/websitebench/harbor/trusted_check.py](tasks/bookshop/tests/websitebench/harbor/trusted_check.py)
- [tasks/breakoutgames-2/tests/websitebench/harbor/business_invariants.py](tasks/breakoutgames-2/tests/websitebench/harbor/business_invariants.py)
- [tasks/breakoutgames-2/tests/websitebench/harbor/formal.py](tasks/breakoutgames-2/tests/websitebench/harbor/formal.py)
- [tasks/breakoutgames-2/tests/websitebench/harbor/incremental_formal.py](tasks/breakoutgames-2/tests/websitebench/harbor/incremental_formal.py)
- [tasks/breakoutgames-2/tests/websitebench/harbor/judge.py](tasks/breakoutgames-2/tests/websitebench/harbor/judge.py)
- [tasks/breakoutgames-2/tests/websitebench/harbor/qualification.py](tasks/breakoutgames-2/tests/websitebench/harbor/qualification.py)
- [tasks/breakoutgames-2/tests/websitebench/harbor/redundancy.py](tasks/breakoutgames-2/tests/websitebench/harbor/redundancy.py)
- [tasks/breakoutgames-2/tests/websitebench/harbor/trusted_check.py](tasks/breakoutgames-2/tests/websitebench/harbor/trusted_check.py)
- [tasks/brooklinen/tests/websitebench/harbor/business_invariants.py](tasks/brooklinen/tests/websitebench/harbor/business_invariants.py)
- [tasks/brooklinen/tests/websitebench/harbor/formal.py](tasks/brooklinen/tests/websitebench/harbor/formal.py)
- [tasks/brooklinen/tests/websitebench/harbor/incremental_formal.py](tasks/brooklinen/tests/websitebench/harbor/incremental_formal.py)
- [tasks/brooklinen/tests/websitebench/harbor/judge.py](tasks/brooklinen/tests/websitebench/harbor/judge.py)
- [tasks/brooklinen/tests/websitebench/harbor/qualification.py](tasks/brooklinen/tests/websitebench/harbor/qualification.py)
- [tasks/brooklinen/tests/websitebench/harbor/redundancy.py](tasks/brooklinen/tests/websitebench/harbor/redundancy.py)
- [tasks/brooklinen/tests/websitebench/harbor/trusted_check.py](tasks/brooklinen/tests/websitebench/harbor/trusted_check.py)
- [tasks/capterra/tests/websitebench/harbor/business_invariants.py](tasks/capterra/tests/websitebench/harbor/business_invariants.py)
- [tasks/capterra/tests/websitebench/harbor/formal.py](tasks/capterra/tests/websitebench/harbor/formal.py)
- [tasks/capterra/tests/websitebench/harbor/incremental_formal.py](tasks/capterra/tests/websitebench/harbor/incremental_formal.py)
- [tasks/capterra/tests/websitebench/harbor/judge.py](tasks/capterra/tests/websitebench/harbor/judge.py)
- [tasks/capterra/tests/websitebench/harbor/qualification.py](tasks/capterra/tests/websitebench/harbor/qualification.py)
- [tasks/capterra/tests/websitebench/harbor/redundancy.py](tasks/capterra/tests/websitebench/harbor/redundancy.py)
- [tasks/capterra/tests/websitebench/harbor/trusted_check.py](tasks/capterra/tests/websitebench/harbor/trusted_check.py)
- [tasks/change/tests/websitebench/harbor/business_invariants.py](tasks/change/tests/websitebench/harbor/business_invariants.py)
- [tasks/change/tests/websitebench/harbor/formal.py](tasks/change/tests/websitebench/harbor/formal.py)
- [tasks/change/tests/websitebench/harbor/incremental_formal.py](tasks/change/tests/websitebench/harbor/incremental_formal.py)
- [tasks/change/tests/websitebench/harbor/judge.py](tasks/change/tests/websitebench/harbor/judge.py)
- [tasks/change/tests/websitebench/harbor/qualification.py](tasks/change/tests/websitebench/harbor/qualification.py)
- [tasks/change/tests/websitebench/harbor/redundancy.py](tasks/change/tests/websitebench/harbor/redundancy.py)
- [tasks/change/tests/websitebench/harbor/trusted_check.py](tasks/change/tests/websitebench/harbor/trusted_check.py)
- [tasks/columbia/tests/websitebench/harbor/business_invariants.py](tasks/columbia/tests/websitebench/harbor/business_invariants.py)
- [tasks/columbia/tests/websitebench/harbor/formal.py](tasks/columbia/tests/websitebench/harbor/formal.py)
- [tasks/columbia/tests/websitebench/harbor/incremental_formal.py](tasks/columbia/tests/websitebench/harbor/incremental_formal.py)
- [tasks/columbia/tests/websitebench/harbor/judge.py](tasks/columbia/tests/websitebench/harbor/judge.py)
- [tasks/columbia/tests/websitebench/harbor/qualification.py](tasks/columbia/tests/websitebench/harbor/qualification.py)
- [tasks/columbia/tests/websitebench/harbor/redundancy.py](tasks/columbia/tests/websitebench/harbor/redundancy.py)
- [tasks/columbia/tests/websitebench/harbor/trusted_check.py](tasks/columbia/tests/websitebench/harbor/trusted_check.py)
- [tasks/crumbl-cookies/tests/websitebench/harbor/business_invariants.py](tasks/crumbl-cookies/tests/websitebench/harbor/business_invariants.py)
- [tasks/crumbl-cookies/tests/websitebench/harbor/formal.py](tasks/crumbl-cookies/tests/websitebench/harbor/formal.py)
- [tasks/crumbl-cookies/tests/websitebench/harbor/incremental_formal.py](tasks/crumbl-cookies/tests/websitebench/harbor/incremental_formal.py)
- [tasks/crumbl-cookies/tests/websitebench/harbor/judge.py](tasks/crumbl-cookies/tests/websitebench/harbor/judge.py)
- [tasks/crumbl-cookies/tests/websitebench/harbor/qualification.py](tasks/crumbl-cookies/tests/websitebench/harbor/qualification.py)
- [tasks/crumbl-cookies/tests/websitebench/harbor/redundancy.py](tasks/crumbl-cookies/tests/websitebench/harbor/redundancy.py)
- [tasks/crumbl-cookies/tests/websitebench/harbor/trusted_check.py](tasks/crumbl-cookies/tests/websitebench/harbor/trusted_check.py)
- [tasks/crunchyroll/tests/websitebench/harbor/business_invariants.py](tasks/crunchyroll/tests/websitebench/harbor/business_invariants.py)
- [tasks/crunchyroll/tests/websitebench/harbor/formal.py](tasks/crunchyroll/tests/websitebench/harbor/formal.py)
- [tasks/crunchyroll/tests/websitebench/harbor/incremental_formal.py](tasks/crunchyroll/tests/websitebench/harbor/incremental_formal.py)
- [tasks/crunchyroll/tests/websitebench/harbor/judge.py](tasks/crunchyroll/tests/websitebench/harbor/judge.py)
- [tasks/crunchyroll/tests/websitebench/harbor/qualification.py](tasks/crunchyroll/tests/websitebench/harbor/qualification.py)
- [tasks/crunchyroll/tests/websitebench/harbor/redundancy.py](tasks/crunchyroll/tests/websitebench/harbor/redundancy.py)
- [tasks/crunchyroll/tests/websitebench/harbor/t3_observable.py](tasks/crunchyroll/tests/websitebench/harbor/t3_observable.py)
- [tasks/crunchyroll/tests/websitebench/harbor/trusted_check.py](tasks/crunchyroll/tests/websitebench/harbor/trusted_check.py)
- [tasks/curology/tests/websitebench/harbor/business_invariants.py](tasks/curology/tests/websitebench/harbor/business_invariants.py)
- [tasks/curology/tests/websitebench/harbor/formal.py](tasks/curology/tests/websitebench/harbor/formal.py)
- [tasks/curology/tests/websitebench/harbor/incremental_formal.py](tasks/curology/tests/websitebench/harbor/incremental_formal.py)
- [tasks/curology/tests/websitebench/harbor/judge.py](tasks/curology/tests/websitebench/harbor/judge.py)
- [tasks/curology/tests/websitebench/harbor/qualification.py](tasks/curology/tests/websitebench/harbor/qualification.py)
- [tasks/curology/tests/websitebench/harbor/redundancy.py](tasks/curology/tests/websitebench/harbor/redundancy.py)
- [tasks/curology/tests/websitebench/harbor/trusted_check.py](tasks/curology/tests/websitebench/harbor/trusted_check.py)
- [tasks/dooney-bourke/tests/websitebench/harbor/business_invariants.py](tasks/dooney-bourke/tests/websitebench/harbor/business_invariants.py)
- [tasks/dooney-bourke/tests/websitebench/harbor/formal.py](tasks/dooney-bourke/tests/websitebench/harbor/formal.py)
- [tasks/dooney-bourke/tests/websitebench/harbor/incremental_formal.py](tasks/dooney-bourke/tests/websitebench/harbor/incremental_formal.py)
- [tasks/dooney-bourke/tests/websitebench/harbor/judge.py](tasks/dooney-bourke/tests/websitebench/harbor/judge.py)
- [tasks/dooney-bourke/tests/websitebench/harbor/qualification.py](tasks/dooney-bourke/tests/websitebench/harbor/qualification.py)
- [tasks/dooney-bourke/tests/websitebench/harbor/redundancy.py](tasks/dooney-bourke/tests/websitebench/harbor/redundancy.py)
- [tasks/dooney-bourke/tests/websitebench/harbor/trusted_check.py](tasks/dooney-bourke/tests/websitebench/harbor/trusted_check.py)
- [tasks/eatthismuch/tests/websitebench/harbor/business_invariants.py](tasks/eatthismuch/tests/websitebench/harbor/business_invariants.py)
- [tasks/eatthismuch/tests/websitebench/harbor/formal.py](tasks/eatthismuch/tests/websitebench/harbor/formal.py)
- [tasks/eatthismuch/tests/websitebench/harbor/incremental_formal.py](tasks/eatthismuch/tests/websitebench/harbor/incremental_formal.py)
- [tasks/eatthismuch/tests/websitebench/harbor/judge.py](tasks/eatthismuch/tests/websitebench/harbor/judge.py)
- [tasks/eatthismuch/tests/websitebench/harbor/qualification.py](tasks/eatthismuch/tests/websitebench/harbor/qualification.py)
- [tasks/eatthismuch/tests/websitebench/harbor/redundancy.py](tasks/eatthismuch/tests/websitebench/harbor/redundancy.py)
- [tasks/eatthismuch/tests/websitebench/harbor/trusted_check.py](tasks/eatthismuch/tests/websitebench/harbor/trusted_check.py)
- [tasks/etsy/tests/websitebench/harbor/business_invariants.py](tasks/etsy/tests/websitebench/harbor/business_invariants.py)
- [tasks/etsy/tests/websitebench/harbor/formal.py](tasks/etsy/tests/websitebench/harbor/formal.py)
- [tasks/etsy/tests/websitebench/harbor/incremental_formal.py](tasks/etsy/tests/websitebench/harbor/incremental_formal.py)
- [tasks/etsy/tests/websitebench/harbor/judge.py](tasks/etsy/tests/websitebench/harbor/judge.py)
- [tasks/etsy/tests/websitebench/harbor/qualification.py](tasks/etsy/tests/websitebench/harbor/qualification.py)
- [tasks/etsy/tests/websitebench/harbor/redundancy.py](tasks/etsy/tests/websitebench/harbor/redundancy.py)
- [tasks/etsy/tests/websitebench/harbor/trusted_check.py](tasks/etsy/tests/websitebench/harbor/trusted_check.py)
- [tasks/eventbrite/tests/websitebench/harbor/business_invariants.py](tasks/eventbrite/tests/websitebench/harbor/business_invariants.py)
- [tasks/eventbrite/tests/websitebench/harbor/formal.py](tasks/eventbrite/tests/websitebench/harbor/formal.py)
- [tasks/eventbrite/tests/websitebench/harbor/judge.py](tasks/eventbrite/tests/websitebench/harbor/judge.py)
- [tasks/eventbrite/tests/websitebench/harbor/qualification.py](tasks/eventbrite/tests/websitebench/harbor/qualification.py)
- [tasks/eventbrite/tests/websitebench/harbor/redundancy.py](tasks/eventbrite/tests/websitebench/harbor/redundancy.py)
- [tasks/eventbrite/tests/websitebench/harbor/trusted_check.py](tasks/eventbrite/tests/websitebench/harbor/trusted_check.py)
- [tasks/everydollar/tests/websitebench/harbor/business_invariants.py](tasks/everydollar/tests/websitebench/harbor/business_invariants.py)
- [tasks/everydollar/tests/websitebench/harbor/formal.py](tasks/everydollar/tests/websitebench/harbor/formal.py)
- [tasks/everydollar/tests/websitebench/harbor/incremental_formal.py](tasks/everydollar/tests/websitebench/harbor/incremental_formal.py)
- [tasks/everydollar/tests/websitebench/harbor/judge.py](tasks/everydollar/tests/websitebench/harbor/judge.py)
- [tasks/everydollar/tests/websitebench/harbor/qualification.py](tasks/everydollar/tests/websitebench/harbor/qualification.py)
- [tasks/everydollar/tests/websitebench/harbor/redundancy.py](tasks/everydollar/tests/websitebench/harbor/redundancy.py)
- [tasks/everydollar/tests/websitebench/harbor/trusted_check.py](tasks/everydollar/tests/websitebench/harbor/trusted_check.py)
- [tasks/everyplate/tests/websitebench/harbor/business_invariants.py](tasks/everyplate/tests/websitebench/harbor/business_invariants.py)
- [tasks/everyplate/tests/websitebench/harbor/formal.py](tasks/everyplate/tests/websitebench/harbor/formal.py)
- [tasks/everyplate/tests/websitebench/harbor/incremental_formal.py](tasks/everyplate/tests/websitebench/harbor/incremental_formal.py)
- [tasks/everyplate/tests/websitebench/harbor/judge.py](tasks/everyplate/tests/websitebench/harbor/judge.py)
- [tasks/everyplate/tests/websitebench/harbor/qualification.py](tasks/everyplate/tests/websitebench/harbor/qualification.py)
- [tasks/everyplate/tests/websitebench/harbor/redundancy.py](tasks/everyplate/tests/websitebench/harbor/redundancy.py)
- [tasks/everyplate/tests/websitebench/harbor/t3_observable.py](tasks/everyplate/tests/websitebench/harbor/t3_observable.py)
- [tasks/everyplate/tests/websitebench/harbor/trusted_check.py](tasks/everyplate/tests/websitebench/harbor/trusted_check.py)
- [tasks/fandango/tests/websitebench/harbor/business_invariants.py](tasks/fandango/tests/websitebench/harbor/business_invariants.py)
- [tasks/fandango/tests/websitebench/harbor/formal.py](tasks/fandango/tests/websitebench/harbor/formal.py)
- [tasks/fandango/tests/websitebench/harbor/incremental_formal.py](tasks/fandango/tests/websitebench/harbor/incremental_formal.py)
- [tasks/fandango/tests/websitebench/harbor/judge.py](tasks/fandango/tests/websitebench/harbor/judge.py)
- [tasks/fandango/tests/websitebench/harbor/qualification.py](tasks/fandango/tests/websitebench/harbor/qualification.py)
- [tasks/fandango/tests/websitebench/harbor/redundancy.py](tasks/fandango/tests/websitebench/harbor/redundancy.py)
- [tasks/fandango/tests/websitebench/harbor/trusted_check.py](tasks/fandango/tests/websitebench/harbor/trusted_check.py)
- [tasks/freshdirect/tests/websitebench/harbor/business_invariants.py](tasks/freshdirect/tests/websitebench/harbor/business_invariants.py)
- [tasks/freshdirect/tests/websitebench/harbor/formal.py](tasks/freshdirect/tests/websitebench/harbor/formal.py)
- [tasks/freshdirect/tests/websitebench/harbor/incremental_formal.py](tasks/freshdirect/tests/websitebench/harbor/incremental_formal.py)
- [tasks/freshdirect/tests/websitebench/harbor/judge.py](tasks/freshdirect/tests/websitebench/harbor/judge.py)
- [tasks/freshdirect/tests/websitebench/harbor/qualification.py](tasks/freshdirect/tests/websitebench/harbor/qualification.py)
- [tasks/freshdirect/tests/websitebench/harbor/redundancy.py](tasks/freshdirect/tests/websitebench/harbor/redundancy.py)
- [tasks/freshdirect/tests/websitebench/harbor/trusted_check.py](tasks/freshdirect/tests/websitebench/harbor/trusted_check.py)
- [tasks/hipcamp/tests/websitebench/harbor/business_invariants.py](tasks/hipcamp/tests/websitebench/harbor/business_invariants.py)
- [tasks/hipcamp/tests/websitebench/harbor/formal.py](tasks/hipcamp/tests/websitebench/harbor/formal.py)
- [tasks/hipcamp/tests/websitebench/harbor/incremental_formal.py](tasks/hipcamp/tests/websitebench/harbor/incremental_formal.py)
- [tasks/hipcamp/tests/websitebench/harbor/judge.py](tasks/hipcamp/tests/websitebench/harbor/judge.py)
- [tasks/hipcamp/tests/websitebench/harbor/qualification.py](tasks/hipcamp/tests/websitebench/harbor/qualification.py)
- [tasks/hipcamp/tests/websitebench/harbor/redundancy.py](tasks/hipcamp/tests/websitebench/harbor/redundancy.py)
- [tasks/hipcamp/tests/websitebench/harbor/trusted_check.py](tasks/hipcamp/tests/websitebench/harbor/trusted_check.py)
- [tasks/hmart/tests/websitebench/harbor/business_invariants.py](tasks/hmart/tests/websitebench/harbor/business_invariants.py)
- [tasks/hmart/tests/websitebench/harbor/formal.py](tasks/hmart/tests/websitebench/harbor/formal.py)
- [tasks/hmart/tests/websitebench/harbor/incremental_formal.py](tasks/hmart/tests/websitebench/harbor/incremental_formal.py)
- [tasks/hmart/tests/websitebench/harbor/judge.py](tasks/hmart/tests/websitebench/harbor/judge.py)
- [tasks/hmart/tests/websitebench/harbor/qualification.py](tasks/hmart/tests/websitebench/harbor/qualification.py)
- [tasks/hmart/tests/websitebench/harbor/redundancy.py](tasks/hmart/tests/websitebench/harbor/redundancy.py)
- [tasks/hmart/tests/websitebench/harbor/trusted_check.py](tasks/hmart/tests/websitebench/harbor/trusted_check.py)
- [tasks/imdb/tests/websitebench/harbor/business_invariants.py](tasks/imdb/tests/websitebench/harbor/business_invariants.py)
- [tasks/imdb/tests/websitebench/harbor/formal.py](tasks/imdb/tests/websitebench/harbor/formal.py)
- [tasks/imdb/tests/websitebench/harbor/incremental_formal.py](tasks/imdb/tests/websitebench/harbor/incremental_formal.py)
- [tasks/imdb/tests/websitebench/harbor/judge.py](tasks/imdb/tests/websitebench/harbor/judge.py)
- [tasks/imdb/tests/websitebench/harbor/qualification.py](tasks/imdb/tests/websitebench/harbor/qualification.py)
- [tasks/imdb/tests/websitebench/harbor/redundancy.py](tasks/imdb/tests/websitebench/harbor/redundancy.py)
- [tasks/imdb/tests/websitebench/harbor/trusted_check.py](tasks/imdb/tests/websitebench/harbor/trusted_check.py)
- [tasks/insureon/tests/websitebench/harbor/business_invariants.py](tasks/insureon/tests/websitebench/harbor/business_invariants.py)
- [tasks/insureon/tests/websitebench/harbor/formal.py](tasks/insureon/tests/websitebench/harbor/formal.py)
- [tasks/insureon/tests/websitebench/harbor/incremental_formal.py](tasks/insureon/tests/websitebench/harbor/incremental_formal.py)
- [tasks/insureon/tests/websitebench/harbor/judge.py](tasks/insureon/tests/websitebench/harbor/judge.py)
- [tasks/insureon/tests/websitebench/harbor/qualification.py](tasks/insureon/tests/websitebench/harbor/qualification.py)
- [tasks/insureon/tests/websitebench/harbor/redundancy.py](tasks/insureon/tests/websitebench/harbor/redundancy.py)
- [tasks/insureon/tests/websitebench/harbor/trusted_check.py](tasks/insureon/tests/websitebench/harbor/trusted_check.py)
- [tasks/insurify/tests/websitebench/harbor/business_invariants.py](tasks/insurify/tests/websitebench/harbor/business_invariants.py)
- [tasks/insurify/tests/websitebench/harbor/formal.py](tasks/insurify/tests/websitebench/harbor/formal.py)
- [tasks/insurify/tests/websitebench/harbor/incremental_formal.py](tasks/insurify/tests/websitebench/harbor/incremental_formal.py)
- [tasks/insurify/tests/websitebench/harbor/judge.py](tasks/insurify/tests/websitebench/harbor/judge.py)
- [tasks/insurify/tests/websitebench/harbor/qualification.py](tasks/insurify/tests/websitebench/harbor/qualification.py)
- [tasks/insurify/tests/websitebench/harbor/redundancy.py](tasks/insurify/tests/websitebench/harbor/redundancy.py)
- [tasks/insurify/tests/websitebench/harbor/trusted_check.py](tasks/insurify/tests/websitebench/harbor/trusted_check.py)
- [tasks/ioby/tests/websitebench/harbor/business_invariants.py](tasks/ioby/tests/websitebench/harbor/business_invariants.py)
- [tasks/ioby/tests/websitebench/harbor/formal.py](tasks/ioby/tests/websitebench/harbor/formal.py)
- [tasks/ioby/tests/websitebench/harbor/incremental_formal.py](tasks/ioby/tests/websitebench/harbor/incremental_formal.py)
- [tasks/ioby/tests/websitebench/harbor/judge.py](tasks/ioby/tests/websitebench/harbor/judge.py)
- [tasks/ioby/tests/websitebench/harbor/qualification.py](tasks/ioby/tests/websitebench/harbor/qualification.py)
- [tasks/ioby/tests/websitebench/harbor/redundancy.py](tasks/ioby/tests/websitebench/harbor/redundancy.py)
- [tasks/ioby/tests/websitebench/harbor/trusted_check.py](tasks/ioby/tests/websitebench/harbor/trusted_check.py)
- [tasks/kanetix-ca/tests/websitebench/harbor/business_invariants.py](tasks/kanetix-ca/tests/websitebench/harbor/business_invariants.py)
- [tasks/kanetix-ca/tests/websitebench/harbor/formal.py](tasks/kanetix-ca/tests/websitebench/harbor/formal.py)
- [tasks/kanetix-ca/tests/websitebench/harbor/incremental_formal.py](tasks/kanetix-ca/tests/websitebench/harbor/incremental_formal.py)
- [tasks/kanetix-ca/tests/websitebench/harbor/judge.py](tasks/kanetix-ca/tests/websitebench/harbor/judge.py)
- [tasks/kanetix-ca/tests/websitebench/harbor/qualification.py](tasks/kanetix-ca/tests/websitebench/harbor/qualification.py)
- [tasks/kanetix-ca/tests/websitebench/harbor/redundancy.py](tasks/kanetix-ca/tests/websitebench/harbor/redundancy.py)
- [tasks/kanetix-ca/tests/websitebench/harbor/trusted_check.py](tasks/kanetix-ca/tests/websitebench/harbor/trusted_check.py)
- [tasks/leetcode/tests/websitebench/harbor/business_invariants.py](tasks/leetcode/tests/websitebench/harbor/business_invariants.py)
- [tasks/leetcode/tests/websitebench/harbor/formal.py](tasks/leetcode/tests/websitebench/harbor/formal.py)
- [tasks/leetcode/tests/websitebench/harbor/incremental_formal.py](tasks/leetcode/tests/websitebench/harbor/incremental_formal.py)
- [tasks/leetcode/tests/websitebench/harbor/judge.py](tasks/leetcode/tests/websitebench/harbor/judge.py)
- [tasks/leetcode/tests/websitebench/harbor/qualification.py](tasks/leetcode/tests/websitebench/harbor/qualification.py)
- [tasks/leetcode/tests/websitebench/harbor/redundancy.py](tasks/leetcode/tests/websitebench/harbor/redundancy.py)
- [tasks/leetcode/tests/websitebench/harbor/trusted_check.py](tasks/leetcode/tests/websitebench/harbor/trusted_check.py)
- [tasks/legalnature/tests/websitebench/harbor/business_invariants.py](tasks/legalnature/tests/websitebench/harbor/business_invariants.py)
- [tasks/legalnature/tests/websitebench/harbor/formal.py](tasks/legalnature/tests/websitebench/harbor/formal.py)
- [tasks/legalnature/tests/websitebench/harbor/incremental_formal.py](tasks/legalnature/tests/websitebench/harbor/incremental_formal.py)
- [tasks/legalnature/tests/websitebench/harbor/judge.py](tasks/legalnature/tests/websitebench/harbor/judge.py)
- [tasks/legalnature/tests/websitebench/harbor/qualification.py](tasks/legalnature/tests/websitebench/harbor/qualification.py)
- [tasks/legalnature/tests/websitebench/harbor/redundancy.py](tasks/legalnature/tests/websitebench/harbor/redundancy.py)
- [tasks/legalnature/tests/websitebench/harbor/trusted_check.py](tasks/legalnature/tests/websitebench/harbor/trusted_check.py)
- [tasks/linkedin/tests/websitebench/harbor/business_invariants.py](tasks/linkedin/tests/websitebench/harbor/business_invariants.py)
- [tasks/linkedin/tests/websitebench/harbor/formal.py](tasks/linkedin/tests/websitebench/harbor/formal.py)
- [tasks/linkedin/tests/websitebench/harbor/incremental_formal.py](tasks/linkedin/tests/websitebench/harbor/incremental_formal.py)
- [tasks/linkedin/tests/websitebench/harbor/judge.py](tasks/linkedin/tests/websitebench/harbor/judge.py)
- [tasks/linkedin/tests/websitebench/harbor/qualification.py](tasks/linkedin/tests/websitebench/harbor/qualification.py)
- [tasks/linkedin/tests/websitebench/harbor/redundancy.py](tasks/linkedin/tests/websitebench/harbor/redundancy.py)
- [tasks/linkedin/tests/websitebench/harbor/trusted_check.py](tasks/linkedin/tests/websitebench/harbor/trusted_check.py)
- [tasks/llbean/tests/websitebench/harbor/business_invariants.py](tasks/llbean/tests/websitebench/harbor/business_invariants.py)
- [tasks/llbean/tests/websitebench/harbor/formal.py](tasks/llbean/tests/websitebench/harbor/formal.py)
- [tasks/llbean/tests/websitebench/harbor/incremental_formal.py](tasks/llbean/tests/websitebench/harbor/incremental_formal.py)
- [tasks/llbean/tests/websitebench/harbor/judge.py](tasks/llbean/tests/websitebench/harbor/judge.py)
- [tasks/llbean/tests/websitebench/harbor/qualification.py](tasks/llbean/tests/websitebench/harbor/qualification.py)
- [tasks/llbean/tests/websitebench/harbor/redundancy.py](tasks/llbean/tests/websitebench/harbor/redundancy.py)
- [tasks/llbean/tests/websitebench/harbor/trusted_check.py](tasks/llbean/tests/websitebench/harbor/trusted_check.py)
- [tasks/lowes/tests/websitebench/harbor/business_invariants.py](tasks/lowes/tests/websitebench/harbor/business_invariants.py)
- [tasks/lowes/tests/websitebench/harbor/formal.py](tasks/lowes/tests/websitebench/harbor/formal.py)
- [tasks/lowes/tests/websitebench/harbor/incremental_formal.py](tasks/lowes/tests/websitebench/harbor/incremental_formal.py)
- [tasks/lowes/tests/websitebench/harbor/judge.py](tasks/lowes/tests/websitebench/harbor/judge.py)
- [tasks/lowes/tests/websitebench/harbor/qualification.py](tasks/lowes/tests/websitebench/harbor/qualification.py)
- [tasks/lowes/tests/websitebench/harbor/redundancy.py](tasks/lowes/tests/websitebench/harbor/redundancy.py)
- [tasks/lowes/tests/websitebench/harbor/trusted_check.py](tasks/lowes/tests/websitebench/harbor/trusted_check.py)
- [tasks/medium/tests/websitebench/harbor/business_invariants.py](tasks/medium/tests/websitebench/harbor/business_invariants.py)
- [tasks/medium/tests/websitebench/harbor/formal.py](tasks/medium/tests/websitebench/harbor/formal.py)
- [tasks/medium/tests/websitebench/harbor/incremental_formal.py](tasks/medium/tests/websitebench/harbor/incremental_formal.py)
- [tasks/medium/tests/websitebench/harbor/judge.py](tasks/medium/tests/websitebench/harbor/judge.py)
- [tasks/medium/tests/websitebench/harbor/qualification.py](tasks/medium/tests/websitebench/harbor/qualification.py)
- [tasks/medium/tests/websitebench/harbor/redundancy.py](tasks/medium/tests/websitebench/harbor/redundancy.py)
- [tasks/medium/tests/websitebench/harbor/trusted_check.py](tasks/medium/tests/websitebench/harbor/trusted_check.py)
- [tasks/meetup/tests/websitebench/harbor/business_invariants.py](tasks/meetup/tests/websitebench/harbor/business_invariants.py)
- [tasks/meetup/tests/websitebench/harbor/formal.py](tasks/meetup/tests/websitebench/harbor/formal.py)
- [tasks/meetup/tests/websitebench/harbor/incremental_formal.py](tasks/meetup/tests/websitebench/harbor/incremental_formal.py)
- [tasks/meetup/tests/websitebench/harbor/judge.py](tasks/meetup/tests/websitebench/harbor/judge.py)
- [tasks/meetup/tests/websitebench/harbor/qualification.py](tasks/meetup/tests/websitebench/harbor/qualification.py)
- [tasks/meetup/tests/websitebench/harbor/redundancy.py](tasks/meetup/tests/websitebench/harbor/redundancy.py)
- [tasks/meetup/tests/websitebench/harbor/trusted_check.py](tasks/meetup/tests/websitebench/harbor/trusted_check.py)
- [tasks/notion/tests/websitebench/harbor/business_invariants.py](tasks/notion/tests/websitebench/harbor/business_invariants.py)
- [tasks/notion/tests/websitebench/harbor/formal.py](tasks/notion/tests/websitebench/harbor/formal.py)
- [tasks/notion/tests/websitebench/harbor/incremental_formal.py](tasks/notion/tests/websitebench/harbor/incremental_formal.py)
- [tasks/notion/tests/websitebench/harbor/judge.py](tasks/notion/tests/websitebench/harbor/judge.py)
- [tasks/notion/tests/websitebench/harbor/qualification.py](tasks/notion/tests/websitebench/harbor/qualification.py)
- [tasks/notion/tests/websitebench/harbor/redundancy.py](tasks/notion/tests/websitebench/harbor/redundancy.py)
- [tasks/notion/tests/websitebench/harbor/trusted_check.py](tasks/notion/tests/websitebench/harbor/trusted_check.py)
- [tasks/ollie/tests/websitebench/harbor/business_invariants.py](tasks/ollie/tests/websitebench/harbor/business_invariants.py)
- [tasks/ollie/tests/websitebench/harbor/formal.py](tasks/ollie/tests/websitebench/harbor/formal.py)
- [tasks/ollie/tests/websitebench/harbor/incremental_formal.py](tasks/ollie/tests/websitebench/harbor/incremental_formal.py)
- [tasks/ollie/tests/websitebench/harbor/judge.py](tasks/ollie/tests/websitebench/harbor/judge.py)
- [tasks/ollie/tests/websitebench/harbor/qualification.py](tasks/ollie/tests/websitebench/harbor/qualification.py)
- [tasks/ollie/tests/websitebench/harbor/redundancy.py](tasks/ollie/tests/websitebench/harbor/redundancy.py)
- [tasks/ollie/tests/websitebench/harbor/trusted_check.py](tasks/ollie/tests/websitebench/harbor/trusted_check.py)
- [tasks/ontario-parks/tests/websitebench/harbor/business_invariants.py](tasks/ontario-parks/tests/websitebench/harbor/business_invariants.py)
- [tasks/ontario-parks/tests/websitebench/harbor/formal.py](tasks/ontario-parks/tests/websitebench/harbor/formal.py)
- [tasks/ontario-parks/tests/websitebench/harbor/incremental_formal.py](tasks/ontario-parks/tests/websitebench/harbor/incremental_formal.py)
- [tasks/ontario-parks/tests/websitebench/harbor/judge.py](tasks/ontario-parks/tests/websitebench/harbor/judge.py)
- [tasks/ontario-parks/tests/websitebench/harbor/qualification.py](tasks/ontario-parks/tests/websitebench/harbor/qualification.py)
- [tasks/ontario-parks/tests/websitebench/harbor/redundancy.py](tasks/ontario-parks/tests/websitebench/harbor/redundancy.py)
- [tasks/ontario-parks/tests/websitebench/harbor/trusted_check.py](tasks/ontario-parks/tests/websitebench/harbor/trusted_check.py)
- [tasks/opentable/tests/websitebench/harbor/business_invariants.py](tasks/opentable/tests/websitebench/harbor/business_invariants.py)
- [tasks/opentable/tests/websitebench/harbor/formal.py](tasks/opentable/tests/websitebench/harbor/formal.py)
- [tasks/opentable/tests/websitebench/harbor/incremental_formal.py](tasks/opentable/tests/websitebench/harbor/incremental_formal.py)
- [tasks/opentable/tests/websitebench/harbor/judge.py](tasks/opentable/tests/websitebench/harbor/judge.py)
- [tasks/opentable/tests/websitebench/harbor/qualification.py](tasks/opentable/tests/websitebench/harbor/qualification.py)
- [tasks/opentable/tests/websitebench/harbor/redundancy.py](tasks/opentable/tests/websitebench/harbor/redundancy.py)
- [tasks/opentable/tests/websitebench/harbor/trusted_check.py](tasks/opentable/tests/websitebench/harbor/trusted_check.py)
- [tasks/petco/tests/websitebench/harbor/business_invariants.py](tasks/petco/tests/websitebench/harbor/business_invariants.py)
- [tasks/petco/tests/websitebench/harbor/formal.py](tasks/petco/tests/websitebench/harbor/formal.py)
- [tasks/petco/tests/websitebench/harbor/incremental_formal.py](tasks/petco/tests/websitebench/harbor/incremental_formal.py)
- [tasks/petco/tests/websitebench/harbor/judge.py](tasks/petco/tests/websitebench/harbor/judge.py)
- [tasks/petco/tests/websitebench/harbor/qualification.py](tasks/petco/tests/websitebench/harbor/qualification.py)
- [tasks/petco/tests/websitebench/harbor/redundancy.py](tasks/petco/tests/websitebench/harbor/redundancy.py)
- [tasks/petco/tests/websitebench/harbor/trusted_check.py](tasks/petco/tests/websitebench/harbor/trusted_check.py)
- [tasks/petfinder/tests/websitebench/harbor/business_invariants.py](tasks/petfinder/tests/websitebench/harbor/business_invariants.py)
- [tasks/petfinder/tests/websitebench/harbor/formal.py](tasks/petfinder/tests/websitebench/harbor/formal.py)
- [tasks/petfinder/tests/websitebench/harbor/incremental_formal.py](tasks/petfinder/tests/websitebench/harbor/incremental_formal.py)
- [tasks/petfinder/tests/websitebench/harbor/judge.py](tasks/petfinder/tests/websitebench/harbor/judge.py)
- [tasks/petfinder/tests/websitebench/harbor/qualification.py](tasks/petfinder/tests/websitebench/harbor/qualification.py)
- [tasks/petfinder/tests/websitebench/harbor/redundancy.py](tasks/petfinder/tests/websitebench/harbor/redundancy.py)
- [tasks/petfinder/tests/websitebench/harbor/t3_observable.py](tasks/petfinder/tests/websitebench/harbor/t3_observable.py)
- [tasks/petfinder/tests/websitebench/harbor/trusted_check.py](tasks/petfinder/tests/websitebench/harbor/trusted_check.py)
- [tasks/petsmart/tests/websitebench/harbor/business_invariants.py](tasks/petsmart/tests/websitebench/harbor/business_invariants.py)
- [tasks/petsmart/tests/websitebench/harbor/formal.py](tasks/petsmart/tests/websitebench/harbor/formal.py)
- [tasks/petsmart/tests/websitebench/harbor/incremental_formal.py](tasks/petsmart/tests/websitebench/harbor/incremental_formal.py)
- [tasks/petsmart/tests/websitebench/harbor/judge.py](tasks/petsmart/tests/websitebench/harbor/judge.py)
- [tasks/petsmart/tests/websitebench/harbor/qualification.py](tasks/petsmart/tests/websitebench/harbor/qualification.py)
- [tasks/petsmart/tests/websitebench/harbor/redundancy.py](tasks/petsmart/tests/websitebench/harbor/redundancy.py)
- [tasks/petsmart/tests/websitebench/harbor/trusted_check.py](tasks/petsmart/tests/websitebench/harbor/trusted_check.py)
- [tasks/ratemyprofessors/tests/websitebench/harbor/business_invariants.py](tasks/ratemyprofessors/tests/websitebench/harbor/business_invariants.py)
- [tasks/ratemyprofessors/tests/websitebench/harbor/formal.py](tasks/ratemyprofessors/tests/websitebench/harbor/formal.py)
- [tasks/ratemyprofessors/tests/websitebench/harbor/incremental_formal.py](tasks/ratemyprofessors/tests/websitebench/harbor/incremental_formal.py)
- [tasks/ratemyprofessors/tests/websitebench/harbor/judge.py](tasks/ratemyprofessors/tests/websitebench/harbor/judge.py)
- [tasks/ratemyprofessors/tests/websitebench/harbor/qualification.py](tasks/ratemyprofessors/tests/websitebench/harbor/qualification.py)
- [tasks/ratemyprofessors/tests/websitebench/harbor/redundancy.py](tasks/ratemyprofessors/tests/websitebench/harbor/redundancy.py)
- [tasks/ratemyprofessors/tests/websitebench/harbor/trusted_check.py](tasks/ratemyprofessors/tests/websitebench/harbor/trusted_check.py)
- [tasks/resy/tests/websitebench/harbor/business_invariants.py](tasks/resy/tests/websitebench/harbor/business_invariants.py)
- [tasks/resy/tests/websitebench/harbor/formal.py](tasks/resy/tests/websitebench/harbor/formal.py)
- [tasks/resy/tests/websitebench/harbor/incremental_formal.py](tasks/resy/tests/websitebench/harbor/incremental_formal.py)
- [tasks/resy/tests/websitebench/harbor/judge.py](tasks/resy/tests/websitebench/harbor/judge.py)
- [tasks/resy/tests/websitebench/harbor/qualification.py](tasks/resy/tests/websitebench/harbor/qualification.py)
- [tasks/resy/tests/websitebench/harbor/redundancy.py](tasks/resy/tests/websitebench/harbor/redundancy.py)
- [tasks/resy/tests/websitebench/harbor/trusted_check.py](tasks/resy/tests/websitebench/harbor/trusted_check.py)
- [tasks/simplify-jobs/tests/websitebench/harbor/business_invariants.py](tasks/simplify-jobs/tests/websitebench/harbor/business_invariants.py)
- [tasks/simplify-jobs/tests/websitebench/harbor/formal.py](tasks/simplify-jobs/tests/websitebench/harbor/formal.py)
- [tasks/simplify-jobs/tests/websitebench/harbor/incremental_formal.py](tasks/simplify-jobs/tests/websitebench/harbor/incremental_formal.py)
- [tasks/simplify-jobs/tests/websitebench/harbor/judge.py](tasks/simplify-jobs/tests/websitebench/harbor/judge.py)
- [tasks/simplify-jobs/tests/websitebench/harbor/qualification.py](tasks/simplify-jobs/tests/websitebench/harbor/qualification.py)
- [tasks/simplify-jobs/tests/websitebench/harbor/redundancy.py](tasks/simplify-jobs/tests/websitebench/harbor/redundancy.py)
- [tasks/simplify-jobs/tests/websitebench/harbor/t3_observable.py](tasks/simplify-jobs/tests/websitebench/harbor/t3_observable.py)
- [tasks/simplify-jobs/tests/websitebench/harbor/trusted_check.py](tasks/simplify-jobs/tests/websitebench/harbor/trusted_check.py)
- [tasks/target/tests/websitebench/harbor/business_invariants.py](tasks/target/tests/websitebench/harbor/business_invariants.py)
- [tasks/target/tests/websitebench/harbor/formal.py](tasks/target/tests/websitebench/harbor/formal.py)
- [tasks/target/tests/websitebench/harbor/incremental_formal.py](tasks/target/tests/websitebench/harbor/incremental_formal.py)
- [tasks/target/tests/websitebench/harbor/judge.py](tasks/target/tests/websitebench/harbor/judge.py)
- [tasks/target/tests/websitebench/harbor/qualification.py](tasks/target/tests/websitebench/harbor/qualification.py)
- [tasks/target/tests/websitebench/harbor/redundancy.py](tasks/target/tests/websitebench/harbor/redundancy.py)
- [tasks/target/tests/websitebench/harbor/trusted_check.py](tasks/target/tests/websitebench/harbor/trusted_check.py)
- [tasks/taskrabbit/tests/websitebench/harbor/business_invariants.py](tasks/taskrabbit/tests/websitebench/harbor/business_invariants.py)
- [tasks/taskrabbit/tests/websitebench/harbor/formal.py](tasks/taskrabbit/tests/websitebench/harbor/formal.py)
- [tasks/taskrabbit/tests/websitebench/harbor/incremental_formal.py](tasks/taskrabbit/tests/websitebench/harbor/incremental_formal.py)
- [tasks/taskrabbit/tests/websitebench/harbor/judge.py](tasks/taskrabbit/tests/websitebench/harbor/judge.py)
- [tasks/taskrabbit/tests/websitebench/harbor/qualification.py](tasks/taskrabbit/tests/websitebench/harbor/qualification.py)
- [tasks/taskrabbit/tests/websitebench/harbor/redundancy.py](tasks/taskrabbit/tests/websitebench/harbor/redundancy.py)
- [tasks/taskrabbit/tests/websitebench/harbor/taskrabbit_business.py](tasks/taskrabbit/tests/websitebench/harbor/taskrabbit_business.py)
- [tasks/taskrabbit/tests/websitebench/harbor/trusted_check.py](tasks/taskrabbit/tests/websitebench/harbor/trusted_check.py)
- [tasks/tripadvisor/tests/websitebench/harbor/business_invariants.py](tasks/tripadvisor/tests/websitebench/harbor/business_invariants.py)
- [tasks/tripadvisor/tests/websitebench/harbor/formal.py](tasks/tripadvisor/tests/websitebench/harbor/formal.py)
- [tasks/tripadvisor/tests/websitebench/harbor/incremental_formal.py](tasks/tripadvisor/tests/websitebench/harbor/incremental_formal.py)
- [tasks/tripadvisor/tests/websitebench/harbor/judge.py](tasks/tripadvisor/tests/websitebench/harbor/judge.py)
- [tasks/tripadvisor/tests/websitebench/harbor/qualification.py](tasks/tripadvisor/tests/websitebench/harbor/qualification.py)
- [tasks/tripadvisor/tests/websitebench/harbor/redundancy.py](tasks/tripadvisor/tests/websitebench/harbor/redundancy.py)
- [tasks/tripadvisor/tests/websitebench/harbor/trusted_check.py](tasks/tripadvisor/tests/websitebench/harbor/trusted_check.py)
- [tasks/tripit/tests/websitebench/harbor/business_invariants.py](tasks/tripit/tests/websitebench/harbor/business_invariants.py)
- [tasks/tripit/tests/websitebench/harbor/formal.py](tasks/tripit/tests/websitebench/harbor/formal.py)
- [tasks/tripit/tests/websitebench/harbor/incremental_formal.py](tasks/tripit/tests/websitebench/harbor/incremental_formal.py)
- [tasks/tripit/tests/websitebench/harbor/judge.py](tasks/tripit/tests/websitebench/harbor/judge.py)
- [tasks/tripit/tests/websitebench/harbor/qualification.py](tasks/tripit/tests/websitebench/harbor/qualification.py)
- [tasks/tripit/tests/websitebench/harbor/redundancy.py](tasks/tripit/tests/websitebench/harbor/redundancy.py)
- [tasks/tripit/tests/websitebench/harbor/tripit_business_laws.py](tasks/tripit/tests/websitebench/harbor/tripit_business_laws.py)
- [tasks/tripit/tests/websitebench/harbor/trusted_check.py](tasks/tripit/tests/websitebench/harbor/trusted_check.py)
- [tasks/ubereats/tests/websitebench/harbor/business_invariants.py](tasks/ubereats/tests/websitebench/harbor/business_invariants.py)
- [tasks/ubereats/tests/websitebench/harbor/formal.py](tasks/ubereats/tests/websitebench/harbor/formal.py)
- [tasks/ubereats/tests/websitebench/harbor/incremental_formal.py](tasks/ubereats/tests/websitebench/harbor/incremental_formal.py)
- [tasks/ubereats/tests/websitebench/harbor/judge.py](tasks/ubereats/tests/websitebench/harbor/judge.py)
- [tasks/ubereats/tests/websitebench/harbor/qualification.py](tasks/ubereats/tests/websitebench/harbor/qualification.py)
- [tasks/ubereats/tests/websitebench/harbor/redundancy.py](tasks/ubereats/tests/websitebench/harbor/redundancy.py)
- [tasks/ubereats/tests/websitebench/harbor/trusted_check.py](tasks/ubereats/tests/websitebench/harbor/trusted_check.py)
- [tasks/warbyparker/tests/websitebench/harbor/business_invariants.py](tasks/warbyparker/tests/websitebench/harbor/business_invariants.py)
- [tasks/warbyparker/tests/websitebench/harbor/formal.py](tasks/warbyparker/tests/websitebench/harbor/formal.py)
- [tasks/warbyparker/tests/websitebench/harbor/incremental_formal.py](tasks/warbyparker/tests/websitebench/harbor/incremental_formal.py)
- [tasks/warbyparker/tests/websitebench/harbor/judge.py](tasks/warbyparker/tests/websitebench/harbor/judge.py)
- [tasks/warbyparker/tests/websitebench/harbor/qualification.py](tasks/warbyparker/tests/websitebench/harbor/qualification.py)
- [tasks/warbyparker/tests/websitebench/harbor/redundancy.py](tasks/warbyparker/tests/websitebench/harbor/redundancy.py)
- [tasks/warbyparker/tests/websitebench/harbor/trusted_check.py](tasks/warbyparker/tests/websitebench/harbor/trusted_check.py)
- [tasks/wayfair/tests/fixtures/cicd/t3_observable.py](tasks/wayfair/tests/fixtures/cicd/t3_observable.py)
- [tasks/wayfair/tests/websitebench/harbor/business_invariants.py](tasks/wayfair/tests/websitebench/harbor/business_invariants.py)
- [tasks/wayfair/tests/websitebench/harbor/formal.py](tasks/wayfair/tests/websitebench/harbor/formal.py)
- [tasks/wayfair/tests/websitebench/harbor/incremental_formal.py](tasks/wayfair/tests/websitebench/harbor/incremental_formal.py)
- [tasks/wayfair/tests/websitebench/harbor/judge.py](tasks/wayfair/tests/websitebench/harbor/judge.py)
- [tasks/wayfair/tests/websitebench/harbor/qualification.py](tasks/wayfair/tests/websitebench/harbor/qualification.py)
- [tasks/wayfair/tests/websitebench/harbor/redundancy.py](tasks/wayfair/tests/websitebench/harbor/redundancy.py)
- [tasks/wayfair/tests/websitebench/harbor/t3_observable.py](tasks/wayfair/tests/websitebench/harbor/t3_observable.py)
- [tasks/wayfair/tests/websitebench/harbor/trusted_check.py](tasks/wayfair/tests/websitebench/harbor/trusted_check.py)
- [tasks/zennioptical/tests/websitebench/harbor/business_invariants.py](tasks/zennioptical/tests/websitebench/harbor/business_invariants.py)
- [tasks/zennioptical/tests/websitebench/harbor/formal.py](tasks/zennioptical/tests/websitebench/harbor/formal.py)
- [tasks/zennioptical/tests/websitebench/harbor/incremental_formal.py](tasks/zennioptical/tests/websitebench/harbor/incremental_formal.py)
- [tasks/zennioptical/tests/websitebench/harbor/judge.py](tasks/zennioptical/tests/websitebench/harbor/judge.py)
- [tasks/zennioptical/tests/websitebench/harbor/qualification.py](tasks/zennioptical/tests/websitebench/harbor/qualification.py)
- [tasks/zennioptical/tests/websitebench/harbor/redundancy.py](tasks/zennioptical/tests/websitebench/harbor/redundancy.py)
- [tasks/zennioptical/tests/websitebench/harbor/trusted_check.py](tasks/zennioptical/tests/websitebench/harbor/trusted_check.py)

</details>



## Purpose and Scope

This page documents the evaluation, verification, and scoring engine components of WebsiteBench, specifically focusing on formal checks (`formal.py`, `incremental_formal.py`), independent business laws (`business_invariants.py`), trusted obligations (`trusted_check.py`), case qualification (`qualification.py`), code redundancy measurement (`redundancy.py`), and deterministic scoring primitives (`judge.py`). These modules work together to execute sealed test case bundles against compiled candidate solutions, enforce business state persistence rules, measure code duplication, and compute deterministic numeric rewards without relying on external LLM evaluators.

Sources: [tasks/amazon/tests/websitebench/harbor/formal.py:1-107](), [tasks/petco/tests/websitebench/harbor/incremental_formal.py:1-51](), [tasks/amc-theatres/tests/websitebench/harbor/business_invariants.py:1-21](), [tasks/insureon/tests/websitebench/harbor/trusted_check.py:1-44](), [tasks/lowes/tests/websitebench/harbor/qualification.py:1-31](), [tasks/ioby/tests/websitebench/harbor/redundancy.py:1-28](), [tasks/etsy/tests/websitebench/harbor/judge.py:1-61]()

---

## 1. Formal Evaluator Core (`formal.py` and `incremental_formal.py`)

The formal evaluator serves as the entry point for running sealed test cases against a compiled candidate executable. It manages browser context provisioning, execution deadlines, sandbox restrictions, and result publishing.

```mermaid
graph TD
    A["CLI / Test Runner"] --> B["evaluate_case_candidate in formal.py"]
    B --> C["load_case_manifest in case_protocol.py"]
    B --> D["compile_candidate in compiler.py"]
    D --> E["ExecutableRuntime start"]
    E --> F["execute_case_manifest in executors.py"]
    F --> G["capture_local_target_session in capture.py"]
    F --> H["compute_case_evaluation in case_protocol.py"]
    H --> I["publish_case_evaluation"]
    
    subgraph "Incremental Selection"
    J["evaluate_selected_case_candidate in incremental_formal.py"] --> K["Filter task_suite & visual_suite"]
    K --> B
    end
```

### Key Functions and Modules

- **`formal.evaluate_case_candidate`**: Orchestrates the entire lifecycle of a candidate evaluation run, setting up temporary directories, enforcing timeouts via `_render_budget_ms` [tasks/amazon/tests/websitebench/harbor/formal.py:129-135](), configuring Playwright browser contexts (`_browser_context`) [tasks/amazon/tests/websitebench/harbor/formal.py:160-204](), and invoking test executors.
- **`incremental_formal.evaluate_selected_case_candidate`**: Adapts the formal evaluation pipeline to run only a subset of cases specified by `formal_case_ids` while preserving the exact semantic structure and schema validations of a full run [tasks/petco/tests/websitebench/harbor/incremental_formal.py:29-51](). It monkey-patches manifest loading and scoring hooks to filter out unselected tasks, checkpoints, and CI/CD checks [tasks/petco/tests/websitebench/harbor/incremental_formal.py:122-185]().

Sources: [tasks/amazon/tests/websitebench/harbor/formal.py:1-204](), [tasks/petco/tests/websitebench/harbor/incremental_formal.py:1-188]()

---

## 2. Independent Business Laws & Invariants (`business_invariants.py`)

To verify state persistence, idempotency, and transactional rollbacks without inspecting candidate database schemas or internal source files, WebsiteBench uses black-box business law assertions defined in `business_invariants.py`.

```mermaid
graph TD
    A["validate_contract"] --> B["execute_law"]
    B --> C["BrowserSession setup actions"]
    C --> D["snapshot 'before' state"]
    D --> E{Law Type}
    E -->|"rejected-write-preserves-state"| F["invalid_write -> snapshot 'rejected'"]
    E -->|"write-survives-restart"| G["restart runtime -> snapshot 'restarted'"]
    E -->|"write-is-idempotent"| H["repeat write -> snapshot 'repeated'"]
    F --> I["assert_law validation"]
    G --> I
    H --> I
    I --> J["BusinessLawFailure or Success"]
```

### Supported Business Laws (`LAWS`)
1. `write-survives-restart`: Verifies that a positive database/state write persists across application restarts (`values["after"] == values["restarted"]`) [tasks/amc-theatres/tests/websitebench/harbor/business_invariants.py:18,46-47]().
2. `rejected-write-preserves-state`: Ensures that an invalid write does not mutate independently read business state (`values["before"] == values["rejected"]`) [tasks/amc-theatres/tests/websitebench/harbor/business_invariants.py:18,48-49]().
3. `write-is-idempotent`: Confirms that repeating an idempotent operation does not alter the resulting state (`values["after"] == values["repeated"]`) [tasks/amc-theatres/tests/websitebench/harbor/business_invariants.py:18,50-51]().
4. `fresh-data-excludes-prior-write`: Ensures fresh data storage does not inherit state from prior data directories [tasks/amc-theatres/tests/websitebench/harbor/business_invariants.py:18,52-53]().

Sources: [tasks/amc-theatres/tests/websitebench/harbor/business_invariants.py:1-134]()

---

## 3. Trusted Candidate Obligations (`trusted_check.py`)

`trusted_check.py` implements security and environment isolation assertions over the public candidate ABI (`executable` binary and scoped HTTP routes).

```mermaid
graph TD
    A["_context load contract"] --> B["_entrypoint validate executable"]
    B --> C["_running startup with ExecutableRuntime"]
    C --> D["Health check readiness polling"]
    D --> E["Execute scoped trusted probes"]
    E --> F{All Probes Pass?}
    F -->|Yes| G["Trusted Check Success"]
    F -->|No| H["TrustedCheckError (Fail Closed)"]
```

### Key Validation Steps
- **Candidate Binary Checks**: Enforces that `executable` exists and has proper regular file and execution permission bits (`stat.S_ISREG` and `0o111`) [tasks/insureon/tests/websitebench/harbor/trusted_check.py:134-143]().
- **Restricted Access Bounds**: Instantiates `ExecutableRuntime` with strict worker access roots and ephemeral directory boundary checks, ensuring candidates cannot escape their designated `DATA_DIR` or access unauthorized system paths [tasks/insureon/tests/websitebench/harbor/trusted_check.py:153-183]().

Sources: [tasks/insureon/tests/websitebench/harbor/trusted_check.py:1-199]()

---

## 4. Qualification Evidence and Synthesis (`qualification.py`)

`qualification.py` manages hash-bound, per-case qualification evidence schemas (`websitebench.harbor.case-qualification-evidence`) that link test cases to their execution verification receipts [tasks/lowes/tests/websitebench/harbor/qualification.py:1-17]().

```mermaid
graph TD
    A["Case Design JSON"] --> B["case_design_sha256 computation"]
    A --> C["Individual Case Records"]
    C --> D["case_sha256 calculation"]
    D --> E{Policy Check}
    E -->|Unqualified| F["build_unqualified_evidence (draft/legacy)"]
    E -->|Qualified| G["build_qualified_evidence (oracle, nop, mutants)"]
    F --> H["qualification_json_bytes (stable output)"]
    G --> H
```

### Evidence Structure
- **Hashes**: Every case is bound via `case_sha256` and the overall suite via `case_design_sha256` [tasks/lowes/tests/websitebench/harbor/qualification.py:57-67,137]().
- **Verification Checks**: Records verdicts for `oracle`, `nop` (no-op agent), and code `mutants` to guarantee that test suites fail when implementations are broken and pass on correct solutions [tasks/lowes/tests/websitebench/harbor/qualification.py:122-126,187-190]().

Sources: [tasks/lowes/tests/websitebench/harbor/qualification.py:1-190]()

---

## 5. Code Redundancy Measurement (`redundancy.py`)

`redundancy.py` performs observation-only clone detection on candidate source trees. It operates completely independently of scoring and reward paths, providing metrics for code duplication alongside final results [tasks/ioby/tests/websitebench/harbor/redundancy.py:1-7]().

```mermaid
graph TD
    A["Candidate Source Tree"] --> B["Scan files & filter EXCLUDED_DIRECTORIES"]
    B --> C["Strip comments & normalize whitespace"]
    C --> D["Slide window (WINDOW_LINES=6)"]
    D --> E["Count exact window matches across tree"]
    E --> F["Compute duplicated_line_ratio & redundancy"]
    F --> G["Observation Report (No effect on score)"]
```

### Metrics Produced
- **`duplicated_line_ratio`**: Share of significant lines residing inside any duplicated window ("how much of this tree is clone") [tasks/ioby/tests/websitebench/harbor/redundancy.py:15-17]().
- **`redundancy`**: Share of lines residing in repeat occurrences that could be factored out ("headline duplication number") [tasks/ioby/tests/websitebench/harbor/redundancy.py:18-22]().

Sources: [tasks/ioby/tests/websitebench/harbor/redundancy.py:1-229]()

---

## 6. Deterministic Scoring and Black-Box Helpers (`judge.py`)

`judge.py` supplies deterministic comparison functions, Playwright browser launch arguments, and visual SSIM scoring routines free of model SDKs or natural language ambiguity [tasks/etsy/tests/websitebench/harbor/judge.py:1-6]().

```mermaid
graph TD
    A["Raw Observation / Response"] --> B["COMPARATORS dispatch"]
    B --> C["exact / normalized_exact / json_contract"]
    B --> D["html_text / regex / set / ordered_list"]
    B --> E["Visual SSIM Checkpoint computation"]
    C --> F["Boolean Verdict"]
    D --> F
    E --> F
```

### Key Capabilities
- **Comparator Dispatch**: Supports strict equality (`exact`), structural checks (`json_contract`), list/set matching, and HTML normalization (`html_text`) [tasks/etsy/tests/websitebench/harbor/judge.py:44-55]().
- **Deterministic Chromium Environment**: Enforces fixed arguments (`DETERMINISTIC_CHROMIUM_ARGS`) and style injections (`DETERMINISTIC_PAGE_STYLE`, `stabilize_page_raster`) to guarantee reproducible visual rendering across different host environments [tasks/etsy/tests/websitebench/harbor/judge.py:38-42,62-130]().

Sources: [tasks/etsy/tests/websitebench/harbor/judge.py:1-204]()

---

