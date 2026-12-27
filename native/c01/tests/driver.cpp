#include "si_foundations/c01.hpp"
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

static std::vector<uint8_t> decode(const std::string &s) {
    auto digit=[](char c)->int { return c>='0'&&c<='9'?c-'0':c>='a'&&c<='f'?c-'a'+10:-1; };
    if(s.size()%2) throw std::runtime_error("odd hex size");
    std::vector<uint8_t> bytes;
    for(std::size_t i=0;i<s.size();i+=2){
        int a=digit(s[i]),b=digit(s[i+1]);
        if(a<0||b<0)throw std::runtime_error("bad hex");
        bytes.push_back(static_cast<uint8_t>(a*16+b));
    }
    return bytes;
}
template<size_t N> static void load(const std::string &s,uint8_t (&out)[N]) {
    auto v=decode(s);if(v.size()!=N)throw std::runtime_error("bad anchor size");
    std::copy(v.begin(),v.end(),out);
}
int main(int argc,char **argv) {
    using namespace si_foundations::c01;
    if(argc!=2)return 2;
    std::ifstream f(argv[1]);if(!f)return 2;
    std::size_t n=0,pass=0;std::string row;
    try {
        while(std::getline(f,row)) {
            std::istringstream ss(row);std::vector<std::string> fields;std::string cell;
            while(std::getline(ss,cell,'\t'))fields.push_back(cell);
            if(fields.size()!=9)return 2;
            Digest approved{};auto digest=decode(fields[2]);
            if(digest.size()!=approved.size())return 2;
            std::copy(digest.begin(),digest.end(),approved.begin());
            std::array<Anchor,2> a{};
            load(fields[3],a[0].frame);load(fields[4],a[0].public_key);
            load(fields[5],a[1].frame);load(fields[6],a[1].public_key);
            auto frame=decode(fields[7]),sig=decode(fields[8]);
            auto result=verify(frame.data(),frame.size(),sig.data(),sig.size(),a,approved);
            std::string actual=si_c01_result_name(static_cast<si_c01_result>(result));
            bool ok=actual==fields[1];
            std::cout<<fields[0]<<'\t'<<fields[1]<<'\t'<<actual<<'\t'<<(ok?"PASS":"FAIL")<<'\n';
            ++n;pass+=ok;
        }
    }catch(const std::exception &e){std::cerr<<e.what()<<'\n';return 2;}
    std::cout<<"C++17: "<<pass<<'/'<<n<<" vectors passed\n";
    return n&&pass==n?0:1;
}
