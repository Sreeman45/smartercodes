import { Globe, Loader2Icon, Search} from "lucide-react";
import "./App.css";
import { useState } from "react";
import ContentCard from "./components/card";

function App() {
  const [url, setUrl] = useState("");
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState([]);
  const fetchData = async () => {
    setLoading(true);
    try {
      await fetch(`http://localhost:8000/search?url=${url}&query=${query}`)
        .then((jsondata) => jsondata.json())
        .then((response) => {
          setData(response.results);
          setLoading(false);
          console.log(response.results)
        })
        .catch((err) => {
          console.log(err);
          setLoading(false);
        });
    } catch (err) {
      console.log(err);
      setLoading(false);
    }
  };
  return (
    <div className="max-width-[1080px] min-h-screen h-auto bg-gray-200 border-[1.5px] border-yellow-500">
      <header className="flex justify-center items-center w-2/3 mx-auto ">
        <div className="mt-5">
          <h1 className="text-black font-bold text-3xl">
            Website Content Search
          </h1>
          <p className="text-lg font-semibold text-gray-600 mt-1">
            Search through your website content with ease
          </p>
        </div>
      </header>
      <main className="w-full mt-2">
        <div className="w-2/3 border-white bg-white h-14 gap-5 rounded-lg flex justify-between  items-center px-2 py-1 mx-auto ">
          <Globe />
          <input
            className="flex-1 outline-none placeholder:text-lg"
            placeholder="enter url here"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
          ></input>
        </div>
        <section className="w-full mt-4">
          <div className="w-2/3 border-white bg-white h-14 gap-5 rounded-lg flex justify-between  items-center px-2 py-1 mx-auto ">
            <Search />
            <input
              className="flex-1 outline-none placeholder:text-lg"
              placeholder="enter your search query"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            ></input>
            <button className="px-3 py-1 cursor-pointer bg-blue-500 rounded-lg  text-white text-lg font-semibold" onClick={fetchData}>
              {loading ? (
                <Loader2Icon className="animate-spin min-w-12" />
              ) : (
                "Search"
              )}
            </button>
          </div>
          {data && data.length > 0 && 
            data.map((item:any,index:number)=><ContentCard key={index} content={item.sentence_chunk} html={item.html_node} percentage={item.similarity}/>)
          }
          
        </section>
      </main>
    </div>
  );
}

export default App;
