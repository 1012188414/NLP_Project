# ST1 可解释性案例（hazard_cat）

从 c1 候选集有 2 个以上候选的 436 条测试样本中随机抽 20 条（种子 42）。每个候选列出检索到的 2 条训练示例。

**评分标准**（看真实标签那一行的示例）：2 = 示例明显支持真实标签；1 = 部分相关；0 = 不相关或有误导。两人独立打分，最后统计平均分和两人一致的比例；TF-IDF 和 E5 分别打分。

| 汇总 | TF-IDF | E5 |
|---|---|---|
| 平均分 | | |
| 两人一致比例 | | |

## 1. Norco—Country Style Vanilla Custard

- 真实标签：biological
- 候选（按概率）：allergens、biological
- 候选 **allergens**
    - TF-IDF："Eastland Food Corp. Issues Allergy Alert on Undeclared Milk in Euro Custard Cakes"（相似度 0.18）
    - TF-IDF："Anderson’s Frozen Custard issues Allergy Alert on Undeclared Peanuts in Pumpkin Ice Cream Pies"（相似度 0.18）
- 候选 **biological**
    - TF-IDF："Country Fresh Voluntary Product Recall"（相似度 0.23）
    - TF-IDF："Country Fresh Expands Voluntary Recall"（相似度 0.22）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 2. The Swan Brewery Company—Emu Export Cans of Beer

- 真实标签：chemical
- 候选（按概率）：packaging defect、allergens、biological、foreign bodies、other hazard、fraud、chemical
- 候选 **packaging defect**
    - TF-IDF："Pinwheel brand Pineapple Gose Beer and Wellington Brewery brand Mix Pack - Vol. 10 recalled due to potential bursting cans"（相似度 0.31）
    - TF-IDF："Caffiend brand Cappuccino Stout Beer recalled due to bursting cans"（相似度 0.26）
- 候选 **allergens**
    - TF-IDF："London Fields Brewery recalls Hackney Hopster Beer due to undeclared allergens"（相似度 0.29）
    - TF-IDF："Peekay International Inc., Expands the Recall For Underclared Sulfites In “Swan Dried Apricot” And “Keshav Dry Apricot”"（相似度 0.17）
- 候选 **biological**
    - TF-IDF："Swan Valley Cheese Company—Fetta Cheese Products"（相似度 0.30）
    - TF-IDF："Norpac Fisheries Export Recalls Shrimp Poke Due to Possible Health Risk"（相似度 0.18）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 3. Xiao Trading Pty Ltd—Frozen Salted Seasoned Crab

- 真实标签：chemical
- 候选（按概率）：biological、chemical、allergens
- 候选 **biological**
    - TF-IDF："T & D Trading Co Pty Ltd—Aroy-D—Mussaman curry soup"（相似度 0.18）
    - TF-IDF："Ballreich Snack Food Company Recalls Bar-B-Q Seasoned Potato Chips Because of Possible Health Risk"（相似度 0.17）
- 候选 **chemical**
    - TF-IDF："Seasoned Tied Chicken recalled due to process residues"（相似度 0.19）
    - TF-IDF："Ming Lee Trading Pty Ltd — Dried black dates"（相似度 0.18）
- 候选 **allergens**
    - TF-IDF："Xiao Trading Pty Ltd—Mikko Ready Mix Coconut Milk Powder 150g"（相似度 0.40）
    - TF-IDF："Daisho brand Seasoned Soup Base for Pot (Kimuchi Nabe Soup) recalled due to undeclared shrimp and crab"（相似度 0.24）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 4. Nov 8_ 2007 CA Firm Recalls Frozen Beef Tamales___

- 真实标签：foreign bodies
- 候选（按概率）：biological、other hazard、allergens、fraud
- 候选 **biological**
    - TF-IDF："Jun 8_ 2007_ Texas Firm Recalls Ground Beef Products___"（相似度 0.35）
    - TF-IDF："oct 6_ 2007 wi firm recalls ground beef products___"（相似度 0.26）
- 候选 **other hazard**
    - TF-IDF："Feb 12_ 2007 PA Firm Recalls ___"（相似度 0.23）
    - TF-IDF："Jun 15_ 2007 WA Firm Recalls ___"（相似度 0.23）
- 候选 **allergens**
    - TF-IDF："Wisconsin Firm Recalls Frozen Chicken Products Due To Misbranding and Undeclared Allergen"（相似度 0.19）
    - TF-IDF："California Firm Recalls Beef Products Due to Misbranding and Undeclared Allergen"（相似度 0.19）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 5. Recall of Bottled Water Suspected of Being Contaminated with Bacillus cereus in the U.S.

- 真实标签：biological
- 候选（按概率）：biological、chemical
- 候选 **biological**
    - TF-IDF："Recall of Additional Batch of Bottled Water Bottled by Celtic Pure due to Microbiological Contamination"（相似度 0.33）
    - TF-IDF："Noodles – Microbial Contamination (Bacillus cereus) – 21 December 2011"（相似度 0.32）
- 候选 **chemical**
    - TF-IDF："Food Alert - A batch of bottled fruit juice drink contaminated with patulin"（相似度 0.30）
    - TF-IDF："Not to consume a batch of bottled fruit juice drink contaminated with patulin"（相似度 0.29）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 6. National Foods Limited—Yoplait Go-Gurt and Yoplait Smackers

- 真实标签：other hazard
- 候选（按概率）：foreign bodies、biological、allergens
- 候选 **foreign bodies**
    - TF-IDF："National Foods Limited—Baby Yoplait and Yoplait Elivaé Yoghurt"（相似度 0.79）
    - TF-IDF："Yoplait UK recalls Yoplait Frubes Variety Pack because it may contain small pieces of metal"（相似度 0.55）
- 候选 **biological**
    - TF-IDF："National Foods—Milk Products"（相似度 0.33）
    - TF-IDF："National Foods Pty Ltd—Tilba Cheese"（相似度 0.21）
- 候选 **allergens**
    - TF-IDF："Sainsbury’s recalls On the Go Spicy Chicken Pasta because of undeclared milk"（相似度 0.15）
    - TF-IDF："National Foods Ltd—Yo-Split Vanilla Yogurt with Muesli 'n Fruit"（相似度 0.14）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 7. 2009 - turkey hill dairy announces voluntary recall of select ice cream flavors following expanded fda investigation of peanut corporation of america

- 真实标签：biological
- 候选（按概率）：biological、allergens
- 候选 **biological**
    - TF-IDF："2009 - kerry, inc. expands voluntary recall of peanut products following expanded fda investigation of peanut corporation of america"（相似度 0.69）
    - TF-IDF："2009 - kerry ingredients & flavours announces voluntary recall of jana's peanut butter cookie following expanded fda investigation of peanut corporation of america"（相似度 0.63）
- 候选 **allergens**
    - TF-IDF："Turkey Hill Dairy Issues Voluntary Recall and Allergy Alert for Undeclared Peanut in Select Chocolate Marshmallow Premium Ice Cream Containers"（相似度 0.40）
    - TF-IDF："Turkey Hill Dairy Issues Class I Voluntary Recall of Select Dutch Chocolate Premium Ice Cream - 48 oz. size"（相似度 0.36）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 8. Parmalat Australia Ltd—Vaalia My First Yoghurt Apple & Raspberry, Vaalia My First Yoghurt Banana, Vaalia My First Yoghurt Vanilla, Vaalia For Toddlers Vanilla/Strawberry (combo pack) and Vaalia For Toddlers Vanilla/Peach (combo pack)

- 真实标签：packaging defect
- 候选（按概率）：foreign bodies、allergens、organoleptic aspects、other hazard
- 候选 **foreign bodies**
    - TF-IDF："Cow & Gate recalls its Sunny Start My First Banana Muesli from 10 Months"（相似度 0.32）
    - TF-IDF："Kaisi (Australia) Pty Ltd  — Rice Balls Snack-Yoghurt Strawberry Flavour 45g"（相似度 0.19）
- 候选 **allergens**
    - TF-IDF："NulacFoods Pty Ltd—No Udder Coconut Yoghurt, Alpine Coconut Yoghurt Natural, Alpine Coconut Yoghurt Passionfruit"（相似度 0.23）
    - TF-IDF："Bake My Day brand Chicken Pot Pie recalled due to undeclared egg"（相似度 0.19）
- 候选 **organoleptic aspects**
    - TF-IDF："Parmalat Australia Ltd—Pauls Vanilla Custard"（相似度 0.25）
    - TF-IDF："Parmalat Australia Ltd—Chocolate flavoured milk UHT Longlife"（相似度 0.11）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 9. Arkansas Firm Recalls Frozen Chicken Products Due To Misbranding and Undeclared Allergens

- 真实标签：allergens
- 候选（按概率）：allergens、fraud
- 候选 **allergens**
    - TF-IDF："Arkansas Firm Recalls Breaded Chicken Products Due To Undeclared Allergen And Misbranding"（相似度 0.75）
    - TF-IDF："Wisconsin Firm Recalls Frozen Chicken Products Due To Misbranding and Undeclared Allergen"（相似度 0.57）
- 候选 **fraud**
    - TF-IDF："Texas Firm Recalls Chicken and Beef Products Due To Misbranding and Undeclared Allergens"（相似度 0.59）
    - TF-IDF："Hawaii Firm Recalls Frozen Pork Products Due To Misbranding and Undeclared Allergen"（相似度 0.47）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 10. 2013 - Swanson Health Products Recalls Full Spectrum Cilantro

- 真实标签：biological
- 候选（按概率）：biological、fraud、other hazard、allergens、foreign bodies
- 候选 **biological**
    - TF-IDF："2013 - Sunburst Foods Recalls Products Because Of Possible Health Risk"（相似度 0.30）
    - TF-IDF："Scenic Rim 4 Real Milk—Unhomogenised Full Cream Milk and Great Tasting Full Cream Milk"（相似度 0.26）
- 候选 **fraud**
    - TF-IDF："california firm recalls various meat products produced without the benefit of full inspection"（相似度 0.27）
    - TF-IDF："Leader Slaughterhouse, LLC Recalls Veal Carcasses Produced Without Full Benefit of Inspection"（相似度 0.19）
- 候选 **other hazard**
    - TF-IDF："Canberra Milk Full Cream 300ml, 500ml and 1L"（相似度 0.20）
    - TF-IDF："Gippsland Jersey — Gippsland Jersey Full Cream Milk 2L and Gippsland Jersey Light Milk 2L"（相似度 0.09）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 11. Coles Supermarkets—Coles Brand RSPCA Approved Chicken Kiev

- 真实标签：allergens
- 候选（按概率）：allergens、foreign bodies、biological、fraud
- 候选 **allergens**
    - TF-IDF："Coles Supermarkets—Coles Brand Chocolate Easter Eggs & Bunnies (Recall Expanded)"（相似度 0.48）
    - TF-IDF："Coles Supermarkets Limited—Coles Thick Beef Burger 500g"（相似度 0.47）
- 候选 **foreign bodies**
    - TF-IDF："Coles Supermarkets—Coles Right Start Fruit and Fibre 600g Breakfast Cereal"（相似度 0.39）
    - TF-IDF："Coles Group Ltd—Coles Smart Buy Frozen Hamburger Patties"（相似度 0.35）
- 候选 **biological**
    - TF-IDF："Coles Supermarkets—Coles "Lite" Sour Cream"（相似度 0.54）
    - TF-IDF："Coles Group Ltd—You'll Love Coles—Basil Pesto Dip"（相似度 0.33）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 12. Young's Seafood Ltd recalls its Chip Shop Extra Large Fish Cakes 2 Pack

- 真实标签：foreign bodies
- 候选（按概率）：foreign bodies、allergens、other hazard、fraud
- 候选 **foreign bodies**
    - TF-IDF："Young’s Chip Shop Extra Large Fish Cakes recalled"（相似度 0.85）
    - TF-IDF："Young’s recalls Chip Shop Fish Cakes because they may contain pieces of plastic and metal"（相似度 0.52）
- 候选 **allergens**
    - TF-IDF："Shirakiku brand Frozen Fish Cakes recalled due to undeclared egg"（相似度 0.22）
    - TF-IDF："Kokkadens Cakes & Bakes brand Cakes recalled due to undeclared egg"（相似度 0.21）
- 候选 **other hazard**
    - TF-IDF："Shores Seafood Pembrokeshire recalls cooked seafood because the products have been produced without approval"（相似度 0.16）
    - TF-IDF："Alpro recalls its Alpro Growing Up Drink (1-3+yrs 1 litre UHT pack) because of insufficient sterilisation"（相似度 0.10）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 13. Glandore Estate Pty Ltd—Assorted Glandore Estate Wines

- 真实标签：other hazard
- 候选（按概率）：biological、chemical、foreign bodies、allergens
- 候选 **biological**
    - TF-IDF："Grand Foods Pty Ltd—KV Dairy Assorted Cheeses"（相似度 0.21）
    - TF-IDF："EKO Australia Pty Ltd—Kamfen Assorted Noodle Products"（相似度 0.20）
- 候选 **chemical**
    - TF-IDF："Woolworths Limited—Home Brand—Assorted Biscuits"（相似度 0.16）
    - TF-IDF："Maleny Dairies Pty Ltd—Maleny Dairies Assorted Milks"（相似度 0.14）
- 候选 **foreign bodies**
    - TF-IDF："Green Monkey Ltd—Assorted Organic Baby Food"（相似度 0.19）
    - TF-IDF："Lenard's Pty Ltd—Minced Chicken products"（相似度 0.10）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 14. Heinz brand Apple Juice from Concentrate recalled due to mould

- 真实标签：biological
- 候选（按概率）：biological、chemical
- 候选 **biological**
    - TF-IDF："Heinz brand Apple Juice from Concentrate recalled due to mould"（相似度 1.00）
    - TF-IDF："Parador Plus brand Bouillon Chicken Concentrate recalled due to yeast and mould"（相似度 0.38）
- 候选 **chemical**
    - TF-IDF："Thirsty Brothers Pty Ltd — Original Juice Company Black Label Cloudy Apple Juice 1.5L"（相似度 0.27）
    - TF-IDF："Aldi Stores (a Limited Partnership) — PICK'D Cloudy Apple Juice 2L"（相似度 0.21）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 15. Maleny Herb and Garlic Feta

- 真实标签：biological
- 候选（按概率）：biological、allergens、fraud、foreign bodies
- 候选 **biological**
    - TF-IDF："Maleny dairies milk"（相似度 0.38）
    - TF-IDF："Casa Dairy Products—Marinated Feta"（相似度 0.26）
- 候选 **allergens**
    - TF-IDF："Fresh Delights Pumpkin and Feta Pizza"（相似度 0.27）
    - TF-IDF："A.S.K. Foods, Inc. Recalls Herb Stuffing with Pork and Veal Product Due to Misbranding and an Undeclared Allergen"（相似度 0.24）
- 候选 **fraud**
    - TF-IDF："True Organic Australian Organic Feta Marinated In Oil With Garlic and Herbs"（相似度 0.32）
    - TF-IDF："Recall of Batches of Donnybrook Fair Pizzas and Garlic Flatbread Due to Mislabelling with the Incorrect Use-by Date"（相似度 0.12）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 16. Salish Sea Foods LP brand Farmed Oysters recalled due to Vibrio parahaemolyticus

- 真实标签：biological
- 候选（按概率）：biological、allergens、foreign bodies
- 候选 **biological**
    - TF-IDF："Canesp Global Distributions S.L. Inc. brand Oysters recalled due to Vibrio parahaemolyticus"（相似度 0.52）
    - TF-IDF："Oysters recalled due to Salmonella"（相似度 0.33）
- 候选 **allergens**
    - TF-IDF："Lidl Ocean Sea Rollmops recalled"（相似度 0.17）
    - TF-IDF："Rocky Mountain Pies brand Sea Salt Caramel Apple Pie recalled due to undeclared almonds"（相似度 0.16）
- 候选 **foreign bodies**
    - TF-IDF："Snack Brands Australia — Kettle Sea Salt & Kettle Rosemary and Sea Salt Chips"（相似度 0.16）
    - TF-IDF："Recall of Giovanni Di Firenze Pink Himalayan Salt and Mediterranean Sea Salt Mills due to Possible Plastic Contamination"（相似度 0.09）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 17. Astrochef LLC. Recalls Pepperoni Stuffed Pizza Sandwich Products due to Misbranding and Undeclared Allergens

- 真实标签：allergens
- 候选（按概率）：allergens、fraud
- 候选 **allergens**
    - TF-IDF："d & d foods, inc. recalls pizza products due to misbranding and undeclared allergens"（相似度 0.57）
    - TF-IDF："Stuffed Foods LLC Recalls Frozen Snack Products Due to Misbranding and an Undeclared Allergen"（相似度 0.46）
- 候选 **fraud**
    - TF-IDF："Ready Dough Pizza Inc. Recalls Pepperoni Pizza Products  Produced Without Benefit of Inspection and also Due to Misbranding and Undeclared Allergens"（相似度 0.54）
    - TF-IDF："California Firm Recalls Raw Stuffed Chicken Product Due To Misbranding and Undeclared Allergens"（相似度 0.44）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 18. Co-operative Food recalls Co-op Sliced Curly Kale because packs may contain thistle

- 真实标签：other hazard
- 候选（按概率）：foreign bodies、allergens、biological
- 候选 **foreign bodies**
    - TF-IDF："Co-op recalls Chicken & Stuffing Sandwich because it may contain metal"（相似度 0.36）
    - TF-IDF："Co-op recalls British 12 Beef Meatballs because they may contain pieces of plastic"（相似度 0.32）
- 候选 **allergens**
    - TF-IDF："Co-op recalls five soup products because of undeclared mustard"（相似度 0.30）
    - TF-IDF："Co-op recalls Hot and Spicy Chicken Wings because of undeclared barley"（相似度 0.26）
- 候选 **biological**
    - TF-IDF："The Co-operative recalls all packs of Truly Irresistible Camembert due to the possible presence of Listeria monocytogenes"（相似度 0.31）
    - TF-IDF："drumsticks products co recalls tahini products because they may contain salmonella"（相似度 0.27）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 19. Sabra Dipping Company Issues Limited Voluntary Recall of a Single SKU of Classic Hummus

- 真实标签：biological
- 候选（按概率）：biological、allergens、foreign bodies
- 候选 **biological**
    - TF-IDF："Recall Announcement: Sabra Dipping Company’s Recall of Hummus Prompts Secondary Recall of Mediterranean Chicken Hummus Sandwich"（相似度 0.57）
    - TF-IDF："Sabra Dipping Company’s Recall Prompts Secondary Recall of Mediterranean Style Chicken With Hummus Sandwiches in Washington Due to Possible Health Risk"（相似度 0.48）
- 候选 **allergens**
    - TF-IDF："Single Selection Classic Original Pate"（相似度 0.30）
    - TF-IDF："Back to Nature Issues Allergy Alert for Limited Number of Classic Crème Cookies Due to Undeclared Milk"（相似度 0.22）
- 候选 **foreign bodies**
    - TF-IDF："Bel Brands USA, Inc. Issues a Nationwide Voluntary Recall Of Merkts Port Wine Cheese Spread Because Of Possible Foreign Bodies Found In a Limited Batch Of Products"（相似度 0.16）
    - TF-IDF："Mondelēz Global LLC Conducts Voluntary Recall of Limited Quantity of Cheese Nips (11 oz. Box) Product in the U.S. Due to Potential Presence of Foreign Material"（相似度 0.15）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

## 20. Sainsbury's recalls Taste the Difference Medjool Dates because of possible contamination with Hepatitis A

- 真实标签：biological
- 候选（按概率）：biological、foreign bodies
- 候选 **biological**
    - TF-IDF："Marks and Spencer recalls Stuffed Medjool Date Selection because of possible contamination with Hepatitis A"（相似度 0.46）
    - TF-IDF："Lidl Recalls a Batch of Deluxe Stuffed Dates Due to the Presence of Salmonella"（相似度 0.22）
- 候选 **foreign bodies**
    - TF-IDF："United With Earth brand Medjool Dates recalled due to presence of insects"（相似度 0.38）
    - TF-IDF："Sainsbury’s Supermarkets Ltd recalls one batch of its own-brand Basic Tea Cakes due to possible contamination with pieces of plastic"（相似度 0.20）

评分（评分人 1 / 评分人 2）：TF-IDF __ / __；E5 __ / __

