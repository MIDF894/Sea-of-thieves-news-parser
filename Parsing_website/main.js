const puppeteer = require("puppeteer");
const fs = require("node:fs");

// Хз че делает, само тут появилось
const { all } = require("axios"); 
const { setTimeout } = require("node:timers/promises");
const { Server } = require("node:http");

(async () => {
    const browser = await puppeteer.launch({headless: true});
    const page = await browser.newPage();

    try{
        await page.goto("https://www.seaofthieves.com/ru/news", { waitUntil: 'networkidle2' });

        // Waiting before download need buttons
        await page.waitForSelector("nav");
        await page.waitForSelector("button.pagination__next-button");
        await page.evaluate(() => 
            document.querySelector("button.pagination__next-button").scrollIntoView()
        );        
        
        // Getting array need buttons
        const navs_value = await page.evaluate(() => 
            Array.from(document.querySelector("nav").querySelectorAll("button")).map(n => ({
                button: n.innerHTML
            }))
        );

        // Getting last news array
        const lastnews = await page.evaluate(() => {
            return Array.from(document.querySelector("section").querySelector("ul").querySelectorAll("a")).map(a => ({
                h3: a.querySelector("h3").textContent.trim(),
                p: a.querySelector("p").textContent.trim(),
                href: a.href,
            }))
        });

        console.log("ПОСЛЕДНИЕ НОВОСТИ:");
        console.log(lastnews);     

        fs.writeFile("lastnews.json", JSON.stringify(lastnews, null, 4), err => {
            if (err) {
                console.error(err);
            } else {}
        });

        // Getting array all of news
        console.log("ВСЕ НОВОСТИ:");
        let allnews = await page.evaluate(() => 
                Array.from(document.querySelectorAll(".span-4-large-tablet")).map(n => ({
                h3: n.querySelector("h3").textContent.trim(),
                p: n.querySelector("p").textContent.trim(),
                href: n.querySelector("a").href,
                }))
        );

        let result_news = [];
        result_news.push(allnews);

        await page.waitForNavigation({ waitUntil: 'networkidle2' })

        for (let i = 0; i < (navs_value.length - 4); i++){
            
            await page.locator("button.pagination__next-button").click();
            await page.waitForSelector("nav");
            await page.waitForSelector("button.pagination__next-button");

            allnews = await page.evaluate(() => 
                Array.from(document.querySelectorAll(".span-4-large-tablet")).map(n => ({
                h3: n.querySelector("h3").textContent.trim(),
                p: n.querySelector("p").textContent.trim(),
                href: n.querySelector("a").href,
                }))
            );

            result_news.push(allnews);
        }

        result_news = result_news.flat();
        console.log(result_news);
        console.log(result_news.length);

        fs.writeFile("allnews.json", JSON.stringify(result_news, null, 4), err => {
            if (err) {
                console.error(err);
            } else {}
        });

    } catch (err) {
        console.error(err);
    }

    await browser.close();
})()