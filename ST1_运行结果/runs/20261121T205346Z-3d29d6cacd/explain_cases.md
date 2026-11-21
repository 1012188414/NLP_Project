# ST1 检索案例（hazard_cat）

从 438 条 LR 多候选样本抽取 20 条，seed=42。
每案展示前三个候选，以及排在其后的真实标签。真值入选时，在 explain_ratings.csv 独立填写两位评分。
2 = 示例明显支持真实标签，1 = 部分相关，0 = 无关或误导。真值漏筛的案例不纳入示例评分。

## 1. Norco—Country Style Vanilla Custard

- ID：test:13，真实标签：biological
- LR 候选：allergens、biological
- 真实标签位置：2
- 候选 **allergens**
    - tfidf："Eastland Food Corp. Issues Allergy Alert on Undeclared Milk in Euro Custard Cakes"（train:1785，相似度 0.18）
    - tfidf："Anderson’s Frozen Custard issues Allergy Alert on Undeclared Peanuts in Pumpkin Ice Cream Pies"（train:1983，相似度 0.18）
- 候选 **biological**
    - tfidf："Country Fresh Voluntary Product Recall"（train:4472，相似度 0.23）
    - tfidf："Country Fresh Expands Voluntary Recall"（train:4481，相似度 0.22）

## 2. The Swan Brewery Company—Emu Export Cans of Beer

- ID：test:17，真实标签：chemical
- LR 候选：packaging defect、allergens、biological、foreign bodies、other hazard、fraud、chemical
- 真实标签位置：7
- 候选 **packaging defect**
    - tfidf："Pinwheel brand Pineapple Gose Beer and Wellington Brewery brand Mix Pack - Vol. 10 recalled due to potential bursting cans"（train:5177，相似度 0.31）
    - tfidf："Caffiend brand Cappuccino Stout Beer recalled due to bursting cans"（train:3498，相似度 0.26）
- 候选 **allergens**
    - tfidf："London Fields Brewery recalls Hackney Hopster Beer due to undeclared allergens"（train:3392，相似度 0.29）
    - tfidf："Peekay International Inc., Expands the Recall For Underclared Sulfites In “Swan Dried Apricot” And “Keshav Dry Apricot”"（train:3822，相似度 0.17）
- 候选 **biological**
    - tfidf："Swan Valley Cheese Company—Fetta Cheese Products"（train:114，相似度 0.30）
    - tfidf："Norpac Fisheries Export Recalls Shrimp Poke Due to Possible Health Risk"（train:4278，相似度 0.18）
- 候选 **chemical**
    - tfidf："Death Wish Coffee Co. Announces Recall of Nitro Cold Brew Cans From Retailers, Online Sales"（train:2356，相似度 0.11）
    - tfidf："Recall of Batches of NutsinBulk Sesame Seeds due to the Presence of the Unauthorised Pesticide Ethylene Oxide"（train:4778，相似度 0.10）

## 3. Xiao Trading Pty Ltd—Frozen Salted Seasoned Crab

- ID：test:18，真实标签：chemical
- LR 候选：biological、chemical、allergens、foreign bodies
- 真实标签位置：2
- 候选 **biological**
    - tfidf："T & D Trading Co Pty Ltd—Aroy-D—Mussaman curry soup"（train:242，相似度 0.18）
    - tfidf："Ballreich Snack Food Company Recalls Bar-B-Q Seasoned Potato Chips Because of Possible Health Risk"（train:5205，相似度 0.17）
- 候选 **chemical**
    - tfidf："Seasoned Tied Chicken recalled due to process residues"（train:4202，相似度 0.19）
    - tfidf："Ming Lee Trading Pty Ltd — Dried black dates"（train:2418，相似度 0.18）
- 候选 **allergens**
    - tfidf："Xiao Trading Pty Ltd—Mikko Ready Mix Coconut Milk Powder 150g"（train:1422，相似度 0.40）
    - tfidf："Daisho brand Seasoned Soup Base for Pot (Kimuchi Nabe Soup) recalled due to undeclared shrimp and crab"（train:2580，相似度 0.24）

## 4. Nov 8_ 2007 CA Firm Recalls Frozen Beef Tamales___

- ID：test:50，真实标签：foreign bodies
- LR 候选：biological、other hazard、allergens、fraud
- 真实标签位置：候选漏筛
- 候选 **biological**
    - tfidf："Jun 8_ 2007_ Texas Firm Recalls Ground Beef Products___"（train:299，相似度 0.35）
    - tfidf："oct 6_ 2007 wi firm recalls ground beef products___"（train:306，相似度 0.26）
- 候选 **other hazard**
    - tfidf："Feb 12_ 2007 PA Firm Recalls ___"（train:282，相似度 0.23）
    - tfidf："Jun 15_ 2007 WA Firm Recalls ___"（train:300，相似度 0.23）
- 候选 **allergens**
    - tfidf："Wisconsin Firm Recalls Frozen Chicken Products Due To Misbranding and Undeclared Allergen"（train:936，相似度 0.19）
    - tfidf："California Firm Recalls Beef Products Due to Misbranding and Undeclared Allergen"（train:1029，相似度 0.19）

## 5. Recall of Bottled Water Suspected of Being Contaminated with Bacillus cereus in the U.S.

- ID：test:53，真实标签：biological
- LR 候选：biological、chemical
- 真实标签位置：1
- 候选 **biological**
    - tfidf："Recall of Additional Batch of Bottled Water Bottled by Celtic Pure due to Microbiological Contamination"（train:3821，相似度 0.33）
    - tfidf："Noodles – Microbial Contamination (Bacillus cereus) – 21 December 2011"（train:591，相似度 0.32）
- 候选 **chemical**
    - tfidf："Food Alert - A batch of bottled fruit juice drink contaminated with patulin"（train:2326，相似度 0.30）
    - tfidf："Not to consume a batch of bottled fruit juice drink contaminated with patulin"（train:4178，相似度 0.29）

## 6. National Foods Limited—Yoplait Go-Gurt and Yoplait Smackers

- ID：test:59，真实标签：other hazard
- LR 候选：foreign bodies、biological、allergens
- 真实标签位置：候选漏筛
- 候选 **foreign bodies**
    - tfidf："National Foods Limited—Baby Yoplait and Yoplait Elivaé Yoghurt"（train:309，相似度 0.79）
    - tfidf："Yoplait UK recalls Yoplait Frubes Variety Pack because it may contain small pieces of metal"（train:5550，相似度 0.55）
- 候选 **biological**
    - tfidf："National Foods—Milk Products"（train:279，相似度 0.33）
    - tfidf："National Foods Pty Ltd—Tilba Cheese"（train:289，相似度 0.21）
- 候选 **allergens**
    - tfidf："Sainsbury’s recalls On the Go Spicy Chicken Pasta because of undeclared milk"（train:5251，相似度 0.15）
    - tfidf："National Foods Ltd—Yo-Split Vanilla Yogurt with Muesli 'n Fruit"（train:63，相似度 0.14）

## 7. 2009 - turkey hill dairy announces voluntary recall of select ice cream flavors following expanded fda investigation of peanut corporation of america

- ID：test:66，真实标签：biological
- LR 候选：biological、allergens
- 真实标签位置：1
- 候选 **biological**
    - tfidf："2009 - kerry, inc. expands voluntary recall of peanut products following expanded fda investigation of peanut corporation of america"（train:863，相似度 0.69）
    - tfidf："2009 - kerry ingredients & flavours announces voluntary recall of jana's peanut butter cookie following expanded fda investigation of peanut corporation of america"（train:878，相似度 0.63）
- 候选 **allergens**
    - tfidf："Turkey Hill Dairy Issues Voluntary Recall and Allergy Alert for Undeclared Peanut in Select Chocolate Marshmallow Premium Ice Cream Containers"（train:5764，相似度 0.40）
    - tfidf："Turkey Hill Dairy Issues Class I Voluntary Recall of Select Dutch Chocolate Premium Ice Cream - 48 oz. size"（train:1926，相似度 0.36）

## 8. 2010 - montalvan's sales, inc. recalls

- ID：test:92，真实标签：biological
- LR 候选：biological、chemical、other hazard
- 真实标签位置：1
- 候选 **biological**
    - tfidf："2010 - ready pac foods, inc. announces voluntary product recall because of possible health risk"（train:488，相似度 0.28）
    - tfidf："Jennie-O Turkey Store Sales, LLC Recalls Raw Ground Turkey Products due to Possible Salmonella Reading Contamination"（train:3170，相似度 0.27）
- 候选 **chemical**
    - tfidf："diamond food sales recalls frozen indian mackerel due to presence of histamine"（train:2999，相似度 0.32）
    - tfidf："Death Wish Coffee Co. Announces Recall of Nitro Cold Brew Cans From Retailers, Online Sales"（train:2356，相似度 0.22）
- 候选 **other hazard**
    - tfidf："MIH Marketing and Sales Recalls Meat and Poultry Products Due To Insanitary Conditions"（train:1870，相似度 0.30）
    - tfidf："Forrester Sales Ltd recalls a batch of Delamere British Hot & Spicy Roast Chicken Wings"（train:2284，相似度 0.28）

## 9. Arkansas Firm Recalls Frozen Chicken Products Due To Misbranding and Undeclared Allergens

- ID：test:181，真实标签：allergens
- LR 候选：allergens、fraud
- 真实标签位置：1
- 候选 **allergens**
    - tfidf："Arkansas Firm Recalls Breaded Chicken Products Due To Undeclared Allergen And Misbranding"（train:802，相似度 0.75）
    - tfidf："Wisconsin Firm Recalls Frozen Chicken Products Due To Misbranding and Undeclared Allergen"（train:936，相似度 0.57）
- 候选 **fraud**
    - tfidf："Texas Firm Recalls Chicken and Beef Products Due To Misbranding and Undeclared Allergens"（train:1151，相似度 0.59）
    - tfidf："Hawaii Firm Recalls Frozen Pork Products Due To Misbranding and Undeclared Allergen"（train:1117，相似度 0.47）

## 10. 2013 - Swanson Health Products Recalls Full Spectrum Cilantro

- ID：test:185，真实标签：biological
- LR 候选：biological、fraud、other hazard、allergens、foreign bodies
- 真实标签位置：1
- 候选 **biological**
    - tfidf："2013 - Sunburst Foods Recalls Products Because Of Possible Health Risk"（train:1097，相似度 0.30）
    - tfidf："Scenic Rim 4 Real Milk—Unhomogenised Full Cream Milk and Great Tasting Full Cream Milk"（train:981，相似度 0.26）
- 候选 **fraud**
    - tfidf："california firm recalls various meat products produced without the benefit of full inspection"（train:953，相似度 0.27）
    - tfidf："Leader Slaughterhouse, LLC Recalls Veal Carcasses Produced Without Full Benefit of Inspection"（train:1251，相似度 0.19）
- 候选 **other hazard**
    - tfidf："Canberra Milk Full Cream 300ml, 500ml and 1L"（train:3148，相似度 0.20）
    - tfidf："Gippsland Jersey — Gippsland Jersey Full Cream Milk 2L and Gippsland Jersey Light Milk 2L"（train:3649，相似度 0.09）

## 11. Coles Supermarkets—Coles Brand RSPCA Approved Chicken Kiev

- ID：test:193，真实标签：allergens
- LR 候选：allergens、foreign bodies、biological、fraud
- 真实标签位置：1
- 候选 **allergens**
    - tfidf："Coles Supermarkets—Coles Brand Chocolate Easter Eggs & Bunnies (Recall Expanded)"（train:1001，相似度 0.48）
    - tfidf："Coles Supermarkets Limited—Coles Thick Beef Burger 500g"（train:975，相似度 0.47）
- 候选 **foreign bodies**
    - tfidf："Coles Supermarkets—Coles Right Start Fruit and Fibre 600g Breakfast Cereal"（train:1080，相似度 0.39）
    - tfidf："Coles Group Ltd—Coles Smart Buy Frozen Hamburger Patties"（train:443，相似度 0.35）
- 候选 **biological**
    - tfidf："Coles Supermarkets—Coles "Lite" Sour Cream"（train:671，相似度 0.54）
    - tfidf："Coles Group Ltd—You'll Love Coles—Basil Pesto Dip"（train:312，相似度 0.33）

## 12. Young's Seafood Ltd recalls its Chip Shop Extra Large Fish Cakes 2 Pack

- ID：test:205，真实标签：foreign bodies
- LR 候选：foreign bodies、allergens、other hazard、fraud
- 真实标签位置：1
- 候选 **foreign bodies**
    - tfidf："Young’s Chip Shop Extra Large Fish Cakes recalled"（train:1059，相似度 0.85）
    - tfidf："Young’s recalls Chip Shop Fish Cakes because they may contain pieces of plastic and metal"（train:2616，相似度 0.52）
- 候选 **allergens**
    - tfidf："Shirakiku brand Frozen Fish Cakes recalled due to undeclared egg"（train:3601，相似度 0.22）
    - tfidf："Kokkadens Cakes & Bakes brand Cakes recalled due to undeclared egg"（train:4679，相似度 0.21）
- 候选 **other hazard**
    - tfidf："Shores Seafood Pembrokeshire recalls cooked seafood because the products have been produced without approval"（train:5118，相似度 0.16）
    - tfidf："Alpro recalls its Alpro Growing Up Drink (1-3+yrs 1 litre UHT pack) because of insufficient sterilisation"（train:2282，相似度 0.10）

## 13. Glandore Estate Pty Ltd—Assorted Glandore Estate Wines

- ID：test:241，真实标签：other hazard
- LR 候选：biological、chemical、foreign bodies、allergens
- 真实标签位置：候选漏筛
- 候选 **biological**
    - tfidf："Grand Foods Pty Ltd—KV Dairy Assorted Cheeses"（train:978，相似度 0.21）
    - tfidf："EKO Australia Pty Ltd—Kamfen Assorted Noodle Products"（train:592，相似度 0.20）
- 候选 **chemical**
    - tfidf："Woolworths Limited—Home Brand—Assorted Biscuits"（train:46，相似度 0.16）
    - tfidf："Maleny Dairies Pty Ltd—Maleny Dairies Assorted Milks"（train:577，相似度 0.14）
- 候选 **foreign bodies**
    - tfidf："Green Monkey Ltd—Assorted Organic Baby Food"（train:590，相似度 0.19）
    - tfidf："Lenard's Pty Ltd—Minced Chicken products"（train:751，相似度 0.10）

## 14. Cleone Foods recalls patties because of incorrect labelling

- ID：test:433，真实标签：fraud
- LR 候选：allergens、fraud
- 真实标签位置：2
- 候选 **allergens**
    - tfidf："Spartan Protein recalls various products because of incorrect allergen labelling"（train:3828，相似度 0.43）
    - tfidf："e h booths recalls sandwiches due to incorrect allergen labelling"（train:2978，相似度 0.40）
- 候选 **fraud**
    - tfidf："Bryans Salads recalls salad products because of incorrect date labelling"（train:5541，相似度 0.41）
    - tfidf："Muscle Food recalls certain meat products due to incorrect use-by date labelling"（train:2595，相似度 0.31）

## 15. Lactantia brand Lactose Free 2% Milk recalled due to presence of brown sediment

- ID：test:607，真实标签：foreign bodies
- LR 候选：foreign bodies、chemical
- 真实标签位置：1
- 候选 **foreign bodies**
    - tfidf："Lactose Free Whole Milk Powder"（train:2951，相似度 0.57）
    - tfidf："Protein Supplies Australia — Lactose Free Whole Milk Powder"（train:2970，相似度 0.42）
- 候选 **chemical**
    - tfidf："Recall of “Bellamy's Organic - Organic Brown Rice Pasta Stars”"（train:4550，相似度 0.20）
    - tfidf："Nutty Club brand nut products recalled due to presence of aflatoxin"（train:2674，相似度 0.19）

## 16. Certain My/Mo brand bulk mochi ice cream products recalled due to undeclared cashew

- ID：test:669，真实标签：allergens
- LR 候选：allergens、biological、chemical
- 真实标签位置：1
- 候选 **allergens**
    - tfidf："Bake My Day brand Chicken Pot Pie recalled due to undeclared egg"（train:4563，相似度 0.25）
    - tfidf："Undeclared cashews in Sicilian Ice Cream brand Pistachio Nut Ice Cream"（train:949，相似度 0.25）
- 候选 **biological**
    - tfidf："The Royal Ice Cream Company, Inc. Recalls Batch Ice Cream Brand Vanilla, Ginger, and Mocha Chip Ice Cream Because of Possible Health Risk"（train:5598，相似度 0.24）
    - tfidf："2012 - Velvet Ice Cream Voluntarily Recalls Some Ice Cream Containing Peanut Products"（train:728，相似度 0.23）
- 候选 **chemical**
    - tfidf："Recall of Certain Batches of Nestle Milkybar Mini Multipack Ice Cream and Nuii Salted Caramel Ice Cream due to the Presence of the Unauthorised Pesticide Ethylene Oxide"（train:5211，相似度 0.19）
    - tfidf："Recall of Certain Batches of Carte D'or Strawberry Ice Cream due to the Presence of the Unauthorised Pesticide Ethylene Oxide"（train:5218，相似度 0.15）

## 17. Astrochef LLC. Recalls Pepperoni Stuffed Pizza Sandwich Products due to Misbranding and Undeclared Allergens

- ID：test:738，真实标签：allergens
- LR 候选：allergens、fraud
- 真实标签位置：1
- 候选 **allergens**
    - tfidf："d & d foods, inc. recalls pizza products due to misbranding and undeclared allergens"（train:2294，相似度 0.57）
    - tfidf："Stuffed Foods LLC Recalls Frozen Snack Products Due to Misbranding and an Undeclared Allergen"（train:4572，相似度 0.46）
- 候选 **fraud**
    - tfidf："Ready Dough Pizza Inc. Recalls Pepperoni Pizza Products  Produced Without Benefit of Inspection and also Due to Misbranding and Undeclared Allergens"（train:5959，相似度 0.54）
    - tfidf："California Firm Recalls Raw Stuffed Chicken Product Due To Misbranding and Undeclared Allergens"（train:662，相似度 0.44）

## 18. Co-operative Food recalls Co-op Sliced Curly Kale because packs may contain thistle

- ID：test:783，真实标签：other hazard
- LR 候选：foreign bodies、allergens、biological
- 真实标签位置：候选漏筛
- 候选 **foreign bodies**
    - tfidf："Co-op recalls Chicken & Stuffing Sandwich because it may contain metal"（train:4130，相似度 0.36）
    - tfidf："Co-op recalls British 12 Beef Meatballs because they may contain pieces of plastic"（train:4861，相似度 0.32）
- 候选 **allergens**
    - tfidf："Co-op recalls five soup products because of undeclared mustard"（train:3359，相似度 0.30）
    - tfidf："Co-op recalls Hot and Spicy Chicken Wings because of undeclared barley"（train:5148，相似度 0.26）
- 候选 **biological**
    - tfidf："The Co-operative recalls all packs of Truly Irresistible Camembert due to the possible presence of Listeria monocytogenes"（train:1518，相似度 0.31）
    - tfidf："drumsticks products co recalls tahini products because they may contain salmonella"（train:3381，相似度 0.27）

## 19. Sabra Dipping Company Issues Limited Voluntary Recall of a Single SKU of Classic Hummus

- ID：test:860，真实标签：biological
- LR 候选：biological、allergens、foreign bodies
- 真实标签位置：1
- 候选 **biological**
    - tfidf："Recall Announcement: Sabra Dipping Company’s Recall of Hummus Prompts Secondary Recall of Mediterranean Chicken Hummus Sandwich"（train:1981，相似度 0.57）
    - tfidf："Sabra Dipping Company’s Recall Prompts Secondary Recall of Mediterranean Style Chicken With Hummus Sandwiches in Washington Due to Possible Health Risk"（train:1978，相似度 0.48）
- 候选 **allergens**
    - tfidf："Single Selection Classic Original Pate"（train:2362，相似度 0.30）
    - tfidf："Back to Nature Issues Allergy Alert for Limited Number of Classic Crème Cookies Due to Undeclared Milk"（train:1607，相似度 0.22）
- 候选 **foreign bodies**
    - tfidf："Bel Brands USA, Inc. Issues a Nationwide Voluntary Recall Of Merkts Port Wine Cheese Spread Because Of Possible Foreign Bodies Found In a Limited Batch Of Products"（train:2391，相似度 0.16）
    - tfidf："Mondelēz Global LLC Conducts Voluntary Recall of Limited Quantity of Cheese Nips (11 oz. Box) Product in the U.S. Due to Potential Presence of Foreign Material"（train:3895，相似度 0.15）

## 20. Sainsbury's recalls Taste the Difference Medjool Dates because of possible contamination with Hepatitis A

- ID：test:866，真实标签：biological
- LR 候选：biological、foreign bodies
- 真实标签位置：1
- 候选 **biological**
    - tfidf："Marks and Spencer recalls Stuffed Medjool Date Selection because of possible contamination with Hepatitis A"（train:5009，相似度 0.46）
    - tfidf："Lidl Recalls a Batch of Deluxe Stuffed Dates Due to the Presence of Salmonella"（train:5463，相似度 0.22）
- 候选 **foreign bodies**
    - tfidf："United With Earth brand Medjool Dates recalled due to presence of insects"（train:2993，相似度 0.38）
    - tfidf："Sainsbury’s Supermarkets Ltd recalls one batch of its own-brand Basic Tea Cakes due to possible contamination with pieces of plastic"（train:641，相似度 0.20）

